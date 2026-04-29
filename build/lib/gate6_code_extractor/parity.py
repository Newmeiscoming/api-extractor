#!/usr/bin/env python3
"""
g6-parity  —  API parity tester for gate6-code-extractor.

Reads a .sh file of curl commands, fires each against both a LOCAL and a
REMOTE server, then compares HTTP status codes and JSON response structure.

Usage:
    g6-parity --sh tests/endpoints.sh \\
               --local  http://localhost:5000 \\
               --remote https://api.prod.example.com

    # If the sh file uses a $BASE_URL variable:
    g6-parity --sh tests/endpoints.sh \\
               --local  http://localhost:5000 \\
               --remote https://api.prod.example.com \\
               --sh-base http://staging.example.com

Exit code: 0 all pass, 1 any fail.
"""

import argparse
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any, List, Optional, Tuple
from urllib.parse import urlparse, urlunparse


# ---------------------------------------------------------------------------
# ANSI colours
# ---------------------------------------------------------------------------

_NO_COLOR = not sys.stdout.isatty()


def _c(code: str, text: str) -> str:
    return text if _NO_COLOR else f"\033[{code}m{text}\033[0m"


green  = lambda t: _c("32", t)
red    = lambda t: _c("31", t)
yellow = lambda t: _c("33", t)
dim    = lambda t: _c("2",  t)
bold   = lambda t: _c("1",  t)


# ---------------------------------------------------------------------------
# Parsing curl commands out of a shell script
# ---------------------------------------------------------------------------

_FLAGS_WITH_ARG = {
    "-H", "--header",
    "-d", "--data", "--data-raw", "--data-binary", "--data-urlencode",
    "-o", "--output",
    "-u", "--user",
    "-A", "--user-agent",
    "-e", "--referer",
    "-F", "--form",
    "--connect-timeout", "--max-time", "-m",
    "-x", "--proxy",
    "--cert", "--key", "--cacert",
    "-X", "--request",
    "--resolve", "--cookie", "-b",
    "--write-out", "-w",
    "--retry", "--limit-rate",
}


def parse_curl_commands(sh_text: str) -> List[str]:
    """Return each curl invocation as a single string (continuations joined)."""
    # Join \ line continuations so each command is one line
    joined = re.sub(r"\\\n\s*", " ", sh_text)
    cmds = []
    for line in joined.splitlines():
        stripped = line.strip()
        if re.search(r"\bcurl\b", stripped) and not stripped.startswith("#"):
            cmds.append(stripped)
    return cmds


def extract_url(curl_cmd: str) -> Optional[str]:
    """Find the URL positional argument inside a curl command."""
    try:
        tokens = shlex.split(curl_cmd)
    except ValueError:
        m = re.search(r"https?://\S+", curl_cmd)
        return m.group(0).strip("'\"") if m else None

    skip = False
    for token in tokens:
        if skip:
            skip = False
            continue
        if token in _FLAGS_WITH_ARG:
            skip = True
            continue
        if token.startswith("-"):
            continue
        if token == "curl":
            continue
        if token.startswith("http://") or token.startswith("https://"):
            return token
    return None


def extract_method(curl_cmd: str) -> str:
    m = re.search(r"(?:-X|--request)\s+([A-Z]+)", curl_cmd)
    return m.group(1) if m else "GET"


def make_label(curl_cmd: str, url: str) -> str:
    p = urlparse(url)
    path = p.path or "/"
    qs   = ("?" + p.query) if p.query else ""
    return f"{extract_method(curl_cmd)} {path}{qs}"


def rewrite_url(original: str, new_base: str) -> str:
    """Swap scheme + host of *original* with those of *new_base*."""
    o = urlparse(original)
    b = urlparse(new_base)
    return urlunparse(o._replace(scheme=b.scheme, netloc=b.netloc))


# ---------------------------------------------------------------------------
# Running curl
# ---------------------------------------------------------------------------

_SENTINEL = "__G6PARITYSTATUS__"


def _build_cmd(curl_cmd: str, new_url: str, original_url: str, ignore_ssl: bool) -> str:
    cmd = curl_cmd.replace(original_url, new_url, 1)
    # Drop flags that would break stdout capture
    cmd = re.sub(r"\s+(?:-o|--output)\s+\S+", "", cmd)
    cmd = re.sub(r"\s+(?:-w|--write-out)\s+\S+", "", cmd)
    cmd = re.sub(r"(?<!\S)(?:-s|--silent)\b", "", cmd)
    # Build extra flags to inject right after 'curl'
    extra = "-s"
    if ignore_ssl:
        extra += " -k"
    extra += f' --write-out "\\n{_SENTINEL}%{{http_code}}"'
    cmd = re.sub(r"\bcurl\b", f"curl {extra}", cmd, count=1)
    return cmd


def run_curl(
    curl_cmd: str,
    base_url: str,
    original_url: str,
    timeout: int,
    ignore_ssl: bool,
) -> Tuple[int, str, str]:
    """
    Execute the curl command against *base_url*.
    Returns (http_status, body, stderr).  Status -1 signals a local error.
    """
    new_url = rewrite_url(original_url, base_url)
    cmd = _build_cmd(curl_cmd, new_url, original_url, ignore_ssl)
    try:
        r = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=timeout
        )
    except subprocess.TimeoutExpired:
        return -1, "", f"timeout after {timeout}s"

    out = r.stdout
    if _SENTINEL in out:
        body, _, code_s = out.rpartition(f"\n{_SENTINEL}")
        try:
            return int(code_s.strip()), body.strip(), r.stderr.strip()
        except ValueError:
            pass
    return -1, out.strip(), r.stderr.strip()


# ---------------------------------------------------------------------------
# JSON shape extraction + diffing
# ---------------------------------------------------------------------------

def json_shape(obj: Any) -> Any:
    """Replace every scalar value with its type name, keeping structure."""
    if isinstance(obj, dict):
        return {k: json_shape(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [json_shape(obj[0])] if obj else []
    if isinstance(obj, bool):
        return "bool"
    if isinstance(obj, int):
        return "int"
    if isinstance(obj, float):
        return "float"
    if isinstance(obj, str):
        return "str"
    if obj is None:
        return "null"
    return type(obj).__name__


def diff_shapes(a: Any, b: Any, path: str = "") -> List[str]:
    """Return a list of human-readable differences between two shapes."""
    diffs: List[str] = []
    loc = path or "(root)"

    if type(a) != type(b):
        # null acts as a wildcard — skip
        if a == "null" or b == "null":
            return []
        diffs.append(f"    {loc}: type mismatch — local={a!r}  remote={b!r}")
        return diffs

    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            child = f"{path}.{k}" if path else k
            if k not in a:
                diffs.append(f"    {child}: key missing in local")
            elif k not in b:
                diffs.append(f"    {child}: key missing in remote")
            else:
                diffs.extend(diff_shapes(a[k], b[k], child))
    elif isinstance(a, list):
        if a and b:
            diffs.extend(diff_shapes(a[0], b[0], f"{path}[*]"))
        elif bool(a) != bool(b):
            diffs.append(f"    {loc}: one side is an empty list")
    else:
        # Both are type-name strings
        if a != b and a != "null" and b != "null":
            diffs.append(f"    {loc}: {a!r} vs {b!r}")
    return diffs


# ---------------------------------------------------------------------------
# Compare one endpoint and print result
# ---------------------------------------------------------------------------

def compare_and_print(
    label: str,
    local:  Tuple[int, str, str],
    remote: Tuple[int, str, str],
    exact:  bool,
) -> bool:
    l_status, l_body, l_err = local
    r_status, r_body, r_err = remote

    status_ok = (l_status == r_status) and l_status != -1
    body_diffs: List[str] = []
    shape_ok = True

    if status_ok:
        if exact:
            shape_ok = l_body == r_body
            if not shape_ok:
                body_diffs = ["    response bodies differ (exact mode)"]
        else:
            try:
                l_json = json.loads(l_body)
                r_json = json.loads(r_body)
                body_diffs = diff_shapes(json_shape(l_json), json_shape(r_json))
                shape_ok = len(body_diffs) == 0
            except json.JSONDecodeError:
                shape_ok = l_body == r_body
                if not shape_ok:
                    body_diffs = ["    non-JSON response bodies differ"]

    passed = status_ok and shape_ok

    tag   = green(bold("PASS")) if passed else red(bold("FAIL"))
    if status_ok:
        status_txt = dim(f"  {l_status} == {r_status}")
    else:
        l_s = str(l_status) if l_status != -1 else "ERR"
        r_s = str(r_status) if r_status != -1 else "ERR"
        status_txt = f"  {red(l_s)} != {red(r_s)}"

    print(f"[{tag}]  {label:<52s}{status_txt}")

    if l_status == -1:
        print(f"        {red('local  error:')} {l_err or 'no response'}")
    if r_status == -1:
        print(f"        {red('remote error:')} {r_err or 'no response'}")

    for d in body_diffs:
        print(yellow(d))

    return passed


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--sh",       required=True, metavar="FILE",
                   help="Shell script containing curl commands to test")
    p.add_argument("--local",    required=True, metavar="URL",
                   help="Local server base URL  (e.g. http://localhost:5000)")
    p.add_argument("--remote",   required=True, metavar="URL",
                   help="Remote/deployed server base URL")
    p.add_argument("--timeout",  type=int, default=30, metavar="SEC",
                   help="Per-request timeout in seconds (default: 30)")
    p.add_argument("--ignore-ssl", action="store_true",
                   help="Skip SSL certificate verification (-k)")
    p.add_argument("--exact",    action="store_true",
                   help="Compare full response bodies, not just JSON shape")
    p.add_argument("--sh-base",  metavar="URL", default=None,
                   help="Base URL baked into the sh file. "
                        "Replaces $BASE_URL / ${BASE_URL} before parsing.")
    p.add_argument("--save-dir", metavar="DIR", default=None,
                   help="Save raw responses to this directory for debugging")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    sh_path = Path(args.sh)
    if not sh_path.exists():
        print(f"ERROR: sh file not found: {sh_path}", file=sys.stderr)
        sys.exit(1)

    sh_text = sh_path.read_text(encoding="utf-8")

    # Expand shell variable if user told us what it is
    if args.sh_base:
        sh_text = sh_text.replace("${BASE_URL}", args.sh_base)
        sh_text = sh_text.replace("$BASE_URL",   args.sh_base)

    cmds = parse_curl_commands(sh_text)
    if not cmds:
        print("ERROR: no curl commands found in the sh file.", file=sys.stderr)
        sys.exit(1)

    save_dir = Path(args.save_dir) if args.save_dir else None
    if save_dir:
        save_dir.mkdir(parents=True, exist_ok=True)

    W = 68
    print()
    print("━" * W)
    print(f"  g6-parity  —  {len(cmds)} command{'s' if len(cmds) != 1 else ''}")
    print(f"  local   →  {args.local}")
    print(f"  remote  →  {args.remote}")
    print(f"  mode       {'exact body' if args.exact else 'JSON shape'}")
    print("━" * W)

    passed_count = 0
    skipped      = 0

    for i, cmd in enumerate(cmds):
        url = extract_url(cmd)
        if not url:
            print(f"{yellow('[SKIP]')}  (no URL found): {cmd[:72]}")
            skipped += 1
            continue

        label    = make_label(cmd, url)
        l_result = run_curl(cmd, args.local,  url, args.timeout, args.ignore_ssl)
        r_result = run_curl(cmd, args.remote, url, args.timeout, args.ignore_ssl)

        if save_dir:
            slug = re.sub(r"[^a-zA-Z0-9_-]", "_", label)[:60]
            (save_dir / f"{i:03d}_{slug}_local.txt").write_text(
                f"STATUS: {l_result[0]}\n\n{l_result[1]}\n\nSTDERR:\n{l_result[2]}",
                encoding="utf-8",
            )
            (save_dir / f"{i:03d}_{slug}_remote.txt").write_text(
                f"STATUS: {r_result[0]}\n\n{r_result[1]}\n\nSTDERR:\n{r_result[2]}",
                encoding="utf-8",
            )

        ok = compare_and_print(label, l_result, r_result, args.exact)
        if ok:
            passed_count += 1

    tested = len(cmds) - skipped
    failed = tested - passed_count

    print("━" * W)
    parts = [
        f"{tested} tested",
        green(f"{passed_count} passed"),
        red(f"{failed} failed") if failed else dim("0 failed"),
    ]
    if skipped:
        parts.append(yellow(f"{skipped} skipped"))
    print("  " + "  |  ".join(parts))
    print("━" * W)
    print()

    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
