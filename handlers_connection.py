"""Connection lifecycle: connect (verify live via /users), list, disconnect,
and shared connection resolution helpers."""
from __future__ import annotations

import json
import uuid

from imperal_sdk import ActionResult

import talentlms_client as tc
from app import chat
from schemas import (
    ConnectTalentlmsParams, ConnectTalentlmsResult, ConnectionIdParams,
    ConnectionList, ConnectionRecord, DeleteResult,
)

_SECRET = "talentlms_connections"


def _mask(value: str) -> str:
    return value[:4] + "…" + value[-4:] if len(value) > 10 else "***"


async def _load_connections(ctx) -> list[dict]:
    raw = await ctx.secrets.get(_SECRET)
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except (TypeError, ValueError):
        return []
    return data if isinstance(data, list) else []


async def _save_connections(ctx, conns: list[dict]) -> None:
    await ctx.secrets.set(_SECRET, json.dumps(conns))


async def resolve_connection(ctx, connection_id: str = "") -> dict | None:
    conns = await _load_connections(ctx)
    if not conns:
        return None
    if connection_id:
        return next((c for c in conns if c.get("id") == connection_id), None)
    return conns[0]


async def resolve_or_error(ctx, connection_id: str = ""):
    conn = await resolve_connection(ctx, connection_id)
    if not conn:
        return None, ActionResult.error(
            tc.TL_NO_CONNECTION,
            "No TalentLMS connection saved (or unknown connection_id) — run connect_talentlms first.",
        )
    return conn, None


@chat.function(
    "connect_talentlms",
    "Connect a TalentLMS portal by saving its subdomain plus API key (Account & Settings > Integrations > "
    "API), after verifying them live against the V2 users endpoint.",
    action_type="write", chain_callable=True, data_model=ConnectTalentlmsResult,
)
async def connect_talentlms(ctx, params: ConnectTalentlmsParams) -> ActionResult:
    """Verify the key live, then persist the connection in the secret slot."""
    sub = params.subdomain.strip()
    key = params.api_key.strip()
    if not sub or not key:
        return ActionResult.error(tc.TL_VALIDATION, "subdomain and api_key are both required.")
    conn = {
        "id": str(uuid.uuid4())[:8],
        "label": params.label.strip() or sub,
        "subdomain": sub,
        "api_key": key,
    }
    try:
        await tc.request(conn, "GET", "/users", params={"limit": 1})
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, f"TalentLMS verification failed: {exc.message}")
    conns = await _load_connections(ctx)
    conns.append(conn)
    await _save_connections(ctx, conns)
    return ActionResult.success(ConnectTalentlmsResult(
        connection=ConnectionRecord(
            id=conn["id"], label=conn["label"],
            subdomain=sub, masked_key=_mask(key),
        ),
        verified=True,
    ), summary="Talentlms connected.")


@chat.function(
    "list_connections",
    "List the connected TalentLMS portals — label, subdomain and masked API key; the key itself is never shown.",
    action_type="read", chain_callable=True, data_model=ConnectionList,
)
async def list_connections(ctx, params: ConnectionIdParams) -> ActionResult:
    conns = await _load_connections(ctx)
    return ActionResult.success(ConnectionList(connections=[
        ConnectionRecord(
            id=c["id"], label=c.get("label", ""), subdomain=c.get("subdomain", ""),
            masked_key=_mask(c.get("api_key", "")),
        )
        for c in conns
    ]), summary="Connections listed.")


@chat.function(
    "disconnect_talentlms",
    "Disconnect a TalentLMS portal: deletes the saved subdomain/API key. Nothing in TalentLMS itself is changed.",
    action_type="destructive", chain_callable=True, data_model=DeleteResult,
)
async def disconnect_talentlms(ctx, params: ConnectionIdParams) -> ActionResult:
    conns = await _load_connections(ctx)
    target = params.connection_id or (conns[0]["id"] if conns else "")
    remaining = [c for c in conns if c.get("id") != target]
    if len(remaining) == len(conns):
        return ActionResult.error(tc.TL_NOT_FOUND, f"No saved connection with id '{target}'.")
    await _save_connections(ctx, remaining)
    return ActionResult.success(DeleteResult(deleted=True, message="Connection removed from Imperal."), summary="Talentlms disconnected.")
