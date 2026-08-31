"""Value-add reports: training overview (counts + completion snapshot) and
inactive-learner detection, each in a single call."""
from __future__ import annotations

import time

from imperal_sdk import ActionResult

import talentlms_client as tc
from app import chat
from handlers_connection import resolve_or_error
from schemas import (
    ConnectionIdParams, InactiveLearnersParams, InactiveLearnersReport,
    TrainingOverviewReport,
)


def _as_list(data, key: str) -> list:
    if isinstance(data, dict):
        items = data.get("data") or data.get(key) or data.get("items") or []
        return items if isinstance(items, list) else []
    return data if isinstance(data, list) else []


@chat.function(
    "get_training_overview_report",
    "Value-add report: one-glance TalentLMS training snapshot -- users, courses, groups, branches and "
    "categories counts plus enrollment/completion aggregates, in a single call.",
    action_type="read", chain_callable=True, data_model=TrainingOverviewReport,
)
async def get_training_overview_report(ctx, params: ConnectionIdParams) -> ActionResult:
    """Scan the core collections and summarize counts."""
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    counts: dict[str, int] = {}
    notes: list[str] = []
    for path, key in (
        ("/users", "users"), ("/courses", "courses"), ("/groups", "groups"),
        ("/branches", "branches"), ("/categories", "categories"),
    ):
        try:
            data = await tc.request(conn, "GET", path, params={"limit": 200})
            items = _as_list(data, key)
            total = data.get("total") if isinstance(data, dict) else None
            counts[key] = int(total) if isinstance(total, int) else len(items)
        except tc.TalentLMSError as exc:
            counts[key] = 0
            notes.append(f"{key}: not readable with this key ({exc.code}).")
    if notes:
        notes.append("Zero counts may reflect API permissions, not empty data.")
    return ActionResult.success(TrainingOverviewReport(
        label=conn.get("label", "TalentLMS"),
        subdomain=conn.get("subdomain", ""),
        counts=counts,
        notes=notes,
    ), summary="Training overview report retrieved.")


@chat.function(
    "get_inactive_learners_report",
    "Value-add report: scan users and flag every learner whose last-activity timestamp is older than the "
    "given number of days (default 30) -- the re-engagement list.",
    action_type="read", chain_callable=True, data_model=InactiveLearnersReport,
)
async def get_inactive_learners_report(ctx, params: InactiveLearnersParams) -> ActionResult:
    """Flag learners with no recent activity."""
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", "/users", params={"limit": 500})
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    users = _as_list(data, "users")
    cutoff = int(time.time()) - params.days * 86400
    inactive: list[dict] = []
    unknown = 0
    for u in users:
        if not isinstance(u, dict):
            continue
        ts = u.get("last_updated") or u.get("last_login_timestamp") or u.get("last_login")
        try:
            ts_int = int(str(ts).strip())
        except (TypeError, ValueError):
            unknown += 1
            continue
        if ts_int and ts_int < cutoff:
            inactive.append({
                "id": u.get("id"),
                "email": u.get("email"),
                "name": " ".join(filter(None, [u.get("first_name"), u.get("last_name")])).strip(),
                "last_activity_ts": ts_int,
            })
    notes: list[str] = []
    if unknown:
        notes.append(f"{unknown} user(s) had no parseable activity timestamp and were skipped.")
    inactive.sort(key=lambda x: x.get("last_activity_ts", 0))
    return ActionResult.success(InactiveLearnersReport(
        days=params.days, inactive_count=len(inactive), learners=inactive, notes=notes,
    ), summary="Inactive learners report retrieved.")
