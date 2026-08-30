"""Extension declaration, secrets, lifecycle hooks.

WHY BYOK: the user's own TalentLMS portal data (learners, courses, groups,
branches, enrollments) is accessed with their own self-serve API key from
Account & Settings > Integrations > API. Nothing is hosted by Imperal.

WHY THIS SURFACE, CONFIRMED against help.talentlms.com article 24874457011356
("TalentLMS API V2") read live 2026-08-30: base URL
https://{subdomain}.talentlms.com/api/v2 with X-API-Key + X-API-Version
(date-format) headers on every request; rate limit 200 calls/5s; API is
available on PAID plans only. Official Postman docs list the exact
users/courses/categories/groups/branches/enrollments endpoints.
"""
from __future__ import annotations

from imperal_sdk import ChatExtension, Extension

ext = Extension(
    "talentlms-connector",
    version="0.1.0",
    display_name="TalentLMS",
    icon="icon.svg",
    capabilities=["talentlms:read", "talentlms:write"],
    description=(
        "Connect your own TalentLMS portal by subdomain + API key -- manage users, courses, categories, "
        "groups, branches and enrollments, plus training overview and inactive-learner reports."
    ),
)

chat = ChatExtension(ext, tool_name="talentlms")

ext.secret(
    "talentlms_connections", "JSON array of saved TalentLMS connections (label + subdomain + API key).",
    required=False, write_mode="extension", max_bytes=65536, rotation_hint_days=365,
)


@ext.health_check
async def health_check(ctx) -> dict:
    """Report connector health: how many saved connections exist."""
    try:
        import handlers_connection as h
        conns = await h._load_connections(ctx)
        return {"status": "ok", "connections": len(conns)}
    except Exception as exc:  # pragma: no cover
        return {"status": "error", "detail": str(exc)}
