# TalentLMS Connector — CONNECTOR_DISCOVERY

Researched 2026-08-30 against help.talentlms.com (article 24874457011356
"TalentLMS API V2", read live this session) + official Postman docs
(documenter.getpostman.com/view/31867199/2sAY548Kou). Task #2689.

## Confirmed public surface (V2)

Base URL (subdomain-scoped):
`https://{subdomain}.talentlms.com/api/v2`

Auth: **API Key in headers**, self-serve:
- Admin → Account & Settings → Integrations tab → API tile → Enable → copy key.
- Headers on every request: `X-API-Key: {key}` and `X-API-Version: YYYY-MM-DD`
  (version is REQUIRED and date-formatted; we pin `2025-01-01`).
- API is available on PAID plans only (not Free plan / Premium trial) —
  stated up front in onboarding.
- Rate limit: 200 calls per 5 seconds; V2 returns rate-limit info in
  response headers. Our client uses bounded 429/5xx retry with jitter.

Resources (per help article + Postman docs):
- **users** — list/get, create, update (PATCH), delete; batch upsert exists (v0.2)
- **courses** — list/get, create; course details incl. content
- **categories** — list/get, create
- **groups** — list/get, create, update; add user to group
- **branches** — list/get, create; branch users
- **enrollments** — enroll user in course; user course progress/completions
- **domain info** — account/domain details

V2 characteristics (from vendor): consistent response structure, structured
error responses with clear codes, REST-style paths (GET/POST/PATCH/DELETE),
paged list endpoints.

Out of scope (v0.2 candidates): batch upsert endpoints, SCIM v2 provisioning,
gamification points, custom reports, eCommerce/courses-for-sale, V1 legacy API.
