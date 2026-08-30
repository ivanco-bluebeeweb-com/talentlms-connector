# TalentLMS Connector — IDEAL_ONBOARDING

The user's first 5 minutes, judged step by step.

## What the user has

A TalentLMS portal on a PAID plan (the API is not available on Free plan or
Premium trial — the app says so up front) and the ability to sign in as an
Administrator. That's all.

## Happy path

1. User opens the app → left sidebar shows a connect form: Label, Portal
   subdomain, API key.
2. "How do I set this up?" → modal explains: sign in as Administrator →
   Account & Settings → Integrations tab → API tile → Enable → copy the key →
   Save. Two minutes, self-serve. Notes the paid-plan requirement and that
   the subdomain is the part before `.talentlms.com` in their portal URL.
3. Pastes subdomain + key, submits → we verify LIVE by reading from the API
   before saving anything. Bad key or a Free-plan portal = clear error,
   nothing stored.
4. Saved connection appears with a masked key.
5. From chat: "list my TalentLMS users" / "enroll user 42 in course 7" /
   "training overview" → works immediately.

## Failure handling

- Wrong key → `TL_AUTH_FAILED` at verify time, nothing saved, message says
  to re-copy the key from the API tile.
- Free-plan portal → TalentLMS itself rejects the call; we surface their
  message verbatim via `TL_FORBIDDEN`, never fabricated data.
- Missing/wrong version header is impossible — the client pins
  `X-API-Version: 2025-01-01` on every request.
- No connection saved → every tool answers `TL_NO_CONNECTION` and names
  connect_talentlms as the next step.

## Trust rules

- The API key lives only in the app's secret slot (`talentlms_connections`);
  panels show a masked form, never the value.
- Disconnect deletes only the saved record in Imperal; the key can be
  disabled anytime in Account & Settings → Integrations → API.
