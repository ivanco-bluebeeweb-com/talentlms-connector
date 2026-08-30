# TalentLMS Connector — PREPARATION

Follows `NEW_APP_TASK_STANDARD.md`. Task #2689. Discovery DONE
(CONNECTOR_DISCOVERY.md — help.talentlms.com article 24874457011356 + official
Postman docs verified live 2026-08-30).

## Layout

- `app.py` — Extension decl (`talentlms-connector`), `chat` ChatExtension,
  secret `talentlms_connections`, health check.
- `main.py` — sys.path setup, module-cache purge, imports ext/chat + handlers + panels.
- `talentlms_client.py` — API-key client (`X-API-Key` + `X-API-Version:
  2025-01-01` headers) against `https://{subdomain}.talentlms.com/api/v2`,
  typed `TalentLMSError`, bounded 429/5xx retry with jitter.
- `schemas.py` — Pydantic params + result models for every tool.
- `handlers_connection.py` — connect (verify via GET /domain or /users?limit=1),
  list_connections, disconnect_talentlms, resolve helpers.
- `handlers_users.py` — list_users, get_user, create_user, update_user, delete_user.
- `handlers_courses.py` — list_courses, get_course, create_course, list_categories,
  create_category.
- `handlers_org.py` — list_groups, get_group, create_group, add_user_to_group,
  list_branches, get_branch, create_branch, list_branch_users.
- `handlers_enrollments.py` — enroll_user_in_course, list_user_courses (progress),
  get_user_progress (per-course completion).
- `handlers_reports.py` — get_training_overview_report (users/courses/groups/
  branches counts + completion summary), get_inactive_learners_report (users with
  no recent login / no course activity).
- `panels.py` (left sidebar connect form + connections), `panels_settings.py`
  (center slot, disconnect only here), unique `icon.svg` (graduation-cap +
  bee-ish spark motif, purple/indigo gradient — NOT the shared 677-byte icon).
- `imperal.json` via `imperal build`; `tool-prices.json` BEFORE deploy;
  `requirements.txt`, `.gitignore`.

## Tool inventory (25 functions — maximum per standing directive)

Connection: connect_talentlms, list_connections, disconnect_talentlms
Users: list_users, get_user, create_user, update_user, delete_user
Courses: list_courses, get_course, create_course, list_categories, create_category
Org: list_groups, get_group, create_group, add_user_to_group, list_branches,
  get_branch, create_branch, list_branch_users
Enrollments: enroll_user_in_course, list_user_courses, get_user_progress
Reports: get_training_overview_report, get_inactive_learners_report

## Pricing plan (before deploy — standing rule)

0: connect/list_connections/disconnect · 8: get/list reads ·
16: creates/updates/enroll/group-add · 24: delete + narrow report · 40: wide report

## Sequencing

1. Discovery ✅ → docs (PREPARATION/IDEAL_ONBOARDING/UI_COMPONENT_PLAN)
2. client → schemas → app/main → handlers → panels → icon
3. validate + build; tool-prices.json; git init + push (public, no secrets)
4. create_app → deploy_app → save_pricing (verify; retry pattern per #2848)
5. submit_for_review → comment + complete #2689
