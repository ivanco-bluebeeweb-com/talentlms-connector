# TalentLMS Connector — UI_COMPONENT_PLAN

Per `~/UI_INTERFACE_STANDARD.md` + `concepts/panels.md`. Written BEFORE
panels.py (per NEW_APP_TASK_STANDARD).

## Left sidebar (`panels.py`, slot left, entry `talentlms_connect`)

- Connect form (only when nothing is connected yet):
  - Label input — placeholder "e.g. Acme training portal".
  - Portal subdomain input — placeholder "e.g. acme (from acme.talentlms.com)".
  - API key input — placeholder "From Account & Settings > Integrations > API".
  - Form stretched full sidebar width; content stretched inside it.
  - Submit via `submit_label` (DUI-correct). Inputs use `param_name`/`placeholder`
    ONLY — the deploy-proven DUI signature (NetSuite lesson this session).
- "How do I set this up?" ghost button → Modal with the 3-step API-key setup
  + the paid-plan requirement. Instructions live ONLY in the modal.
- Connected state: list of saved connections (label + subdomain + masked key),
  separated by dividers.
- "App settings" secondary button, ALWAYS the last element.

## Center slot (`panels_settings.py`, entry `talentlms_settings`)

- Saved connections with masked metadata (subdomain + masked key; never values).
- Disconnect per connection — HERE ONLY, via ui.Form
  `defaults={"connection_id": ...}` (DUI-correct).

## Secrets panel

- Standard `talentlms_secrets` panel (right slot) — values never echoed.

## Icon

- Unique `icon.svg`: rounded-square, violet→indigo gradient, graduation-cap
  silhouette built from simple paths with a small spark accent. NOT the
  shared 677-byte icon.
