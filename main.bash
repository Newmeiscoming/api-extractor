# cURL Commands Extracted from PBLogger-1170 (2026-04-23)
# Total unique API requests: 18

# ── 1. Login / MEID Auth
# URL: https://testapi.poolbrain.com/meid
curl -X POST 'https://testapi.poolbrain.com/meid' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'requestCompanyId: 287' \
  -H 'Content-Type: application/json' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'X-AUTH-TOKEN: iJ3f34MaA1554d3943c5FSr3853zD4G44R54a2GL34Z4834yQ42nk523452CG5Sn' \
  -H 'Content-Type: application/json' \
  -d '{
  "version": "26.3.1",
  "manualLogin": false,
  "currentBuildVersion": "252",
  "meid": "8E5A65C0-7AAF-476E-896F-612D06A1BD78",
  "type": "iOS",
  "currentAppVersion": "1.0",
  "identifier": "iPhone16,1",
  "timeSource": "truetime",
  "saveTime": "2026-04-23T10:21:30 +0530",
  "model": "iPhone15Pro",
  "companyId": "287",
  "phoneNumber": "7582890173"
}'

# ── 2. Sync Route
# URL: https://testapi.poolbrain.com/sync_route
curl -X POST 'https://testapi.poolbrain.com/sync_route' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'requestCompanyId: 287' \
  -H 'Content-Type: application/json' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'Content-Type: application/json' \
  -d '{
  "technicianId": "1170",
  "date": "2026-04-23"
}'

# ── 3. Tech Permissions
# URL: https://testapi.poolbrain.com/tech_permission_for_custDetails?techId=1170&companyId=287
curl -X GET 'https://testapi.poolbrain.com/tech_permission_for_custDetails?techId=1170&companyId=287' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'requestCompanyId: 287' \
  -H 'Content-Type: application/json' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254'

# ── 4. Checklist Sync
# URL: https://testapi.poolbrain.com/checklist_sync?&userId=1170
curl -X GET 'https://testapi.poolbrain.com/checklist_sync?&userId=1170' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'Content-Type: application/json' \
  -H 'requestCompanyId: 287' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf'

# ── 5. Sync Weather Data
# URL: https://testapi.poolbrain.com/sync_weather_data?companyId=287
curl -X GET 'https://testapi.poolbrain.com/sync_weather_data?companyId=287' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'Content-Type: application/json' \
  -H 'requestCompanyId: 287'

# ── 6. Address Sync
# URL: https://testapi.poolbrain.com/address_sync?updateTime=&routeUpdateTime=&userId=1170&offset=0&limit=500&rc=1&routeId=1309
curl -X GET 'https://testapi.poolbrain.com/address_sync?updateTime=&routeUpdateTime=&userId=1170&offset=0&limit=500&rc=1&routeId=1309' \
  -H 'requestCompanyId: 287' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'Content-Type: application/json' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254'

# ── 7. Address Sync
# URL: https://testapi.poolbrain.com/address_sync?updateTime=&routeUpdateTime=&userId=1170&offset=0&limit=500&rc=1
curl -X GET 'https://testapi.poolbrain.com/address_sync?updateTime=&routeUpdateTime=&userId=1170&offset=0&limit=500&rc=1' \
  -H 'requestCompanyId: 287' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'Content-Type: application/json' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254'

# ── 8. Route Filter Template
# URL: https://testapi.poolbrain.com/route_filter_template?getDefaultTemplate=true
curl -X GET 'https://testapi.poolbrain.com/route_filter_template?getDefaultTemplate=true' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'Content-Type: application/json' \
  -H 'requestCompanyId: 287' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf'

# ── 9. Non-Routed Addresses
# URL: https://testapi.poolbrain.com/nonrouted_addresses
curl -X POST 'https://testapi.poolbrain.com/nonrouted_addresses' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'Content-Type: application/json' \
  -H 'requestCompanyId: 287' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'Content-Type: application/json' \
  -d '{
  "limit": 99000,
  "isApp": 1,
  "offset": 0,
  "searchKey": "",
  "date": "2026-04-23"
}'

# ── 10. Non-Routed Jobs
# URL: https://testapi.poolbrain.com/nonrouted_jobs
curl -X POST 'https://testapi.poolbrain.com/nonrouted_jobs' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'requestCompanyId: 287' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'Content-Type: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "offset": 0,
  "jobType": "0,1,2",
  "limit": 99000,
  "date": "2026-04-23",
  "isApp": 1,
  "searchKey": ""
}'

# ── 11. Route Property List
# URL: https://testapi.poolbrain.com/route_property_list
curl -X POST 'https://testapi.poolbrain.com/route_property_list' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'requestCompanyId: 287' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'Content-Type: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "typeFilter": [],
  "offset": 0,
  "statusFilter": [],
  "tags": [],
  "isApp": 1,
  "techFilter": [],
  "date": "2026-04-23",
  "limit": 1000,
  "searchKey": ""
}'

# ── 12. Route Property Address List
# URL: https://testapi.poolbrain.com/route_property_address_list
curl -X POST 'https://testapi.poolbrain.com/route_property_address_list' \
  -H 'requestCompanyId: 287' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'Content-Type: application/json' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'Content-Type: application/json' \
  -d '{
  "propertyId": [
    1309
  ],
  "typeFilter": [],
  "date": "2026-04-23",
  "tags": [],
  "statusFilter": [],
  "isApp": 1,
  "techFilter": []
}'

# ── 13. Quote List
# URL: https://testapi.poolbrain.com/quote_list?sortOrder=desc&sortColumn=quoteDate&offset=0&limit=30&technicianId=1170&duration=90%20days&isApp=1
curl -X GET 'https://testapi.poolbrain.com/quote_list?sortOrder=desc&sortColumn=quoteDate&offset=0&limit=30&technicianId=1170&duration=90%20days&isApp=1'

# ── 14. Property Last 4 Visits
# URL: https://testapi.poolbrain.com/property_last_four_visits?addressId=61987115&waterbodyId=741458
curl -X GET 'https://testapi.poolbrain.com/property_last_four_visits?addressId=61987115&waterbodyId=741458' \
  -H 'Content-Type: application/json' \
  -H 'requestCompanyId: 287' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf'

# ── 15. Chemical History
# URL: https://testapi.poolbrain.com/chemical_history?companyId=287&addressId=61999117&waterbodyId=740676&duration=30%20days
curl -X GET 'https://testapi.poolbrain.com/chemical_history?companyId=287&addressId=61999117&waterbodyId=740676&duration=30%20days'

# ── 16. Chemical History
# URL: https://testapi.poolbrain.com/chemical_history?companyId=287&addressId=61999117&waterbodyId=740676&duration=1%20year
curl -X GET 'https://testapi.poolbrain.com/chemical_history?companyId=287&addressId=61999117&waterbodyId=740676&duration=1%20year'

# ── 17. Customer Job List
# URL: https://testapi.poolbrain.com/customer_job_list_app?limit=100&addressId=61999117&offset=0&filterDuration=30%20days
curl -X GET 'https://testapi.poolbrain.com/customer_job_list_app?limit=100&addressId=61999117&offset=0&filterDuration=30%20days' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'requestCompanyId: 287' \
  -H 'Content-Type: application/json'

# ── 18. Customer Notes List
# URL: https://testapi.poolbrain.com/customer_notes_list?customerId=46999132
curl -X GET 'https://testapi.poolbrain.com/customer_notes_list?customerId=46999132' \
  -H 'requestCompanyId: 287' \
  -H 'Content-Type: application/json' \
  -H 'X-AUTH-TOKEN: 5uR0X5z59D32N432Q253EJu5vI73B4Nn044l3E183Q343234344bch234Oy2L254' \
  -H 'X-API-KEY: 2d1f05f134e341fb83a539a37aebeed0' \
  -H 'PB-UserAgent: G$8vX!pQz7@WmT2#dL9^KbYf'