"""Org-structure tools: groups and branches (list/get/create, add user to
group, list branch users)."""
from __future__ import annotations

from imperal_sdk import ActionResult

import talentlms_client as tc
from app import chat
from handlers_connection import resolve_or_error
from schemas import (
    AddUserToGroupParams, BranchDetail, BranchList, BranchWriteResult,
    CreateBranchParams, CreateGroupParams, GroupDetail, GroupIdParams,
    GroupList, GroupWriteResult, ListUsersParams, BranchIdParams,
    UserList,
)


def _as_list(data, key: str) -> list:
    if isinstance(data, dict):
        items = data.get("data") or data.get(key) or data.get("items") or []
        return items if isinstance(items, list) else []
    return data if isinstance(data, list) else []


@chat.function(
    "list_groups",
    "List groups in the connected TalentLMS portal, with limit/offset pagination.",
    action_type="read", chain_callable=True, data_model=GroupList,
)
async def list_groups(ctx, params: ListUsersParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", "/groups", params={"limit": params.limit, "offset": params.offset})
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(GroupList(groups=_as_list(data, "groups"), total=data.get("total") if isinstance(data, dict) else None), summary="Groups listed.")


@chat.function(
    "get_group",
    "Read one TalentLMS group in full by id.",
    action_type="read", chain_callable=True, data_model=GroupDetail,
)
async def get_group(ctx, params: GroupIdParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", f"/groups/{params.group_id}")
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(GroupDetail(group=data if isinstance(data, dict) else {"raw": data}), summary="Group retrieved.")


@chat.function(
    "create_group",
    "Create a new TalentLMS group by name (with an optional description).",
    action_type="write", chain_callable=True, data_model=GroupWriteResult,
)
async def create_group(ctx, params: CreateGroupParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    body: dict = {"name": params.name}
    if params.description.strip():
        body["description"] = params.description.strip()
    try:
        data = await tc.request(conn, "POST", "/groups", body=body)
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(GroupWriteResult(ok=True, group=data if isinstance(data, dict) else {"raw": data}), summary="Group created.")


@chat.function(
    "add_user_to_group",
    "Add an existing user to an existing TalentLMS group.",
    action_type="write", chain_callable=True, data_model=GroupWriteResult,
)
async def add_user_to_group(ctx, params: AddUserToGroupParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "POST", f"/groups/{params.group_id}/users", body={"user_id": params.user_id})
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(GroupWriteResult(ok=True, group=data if isinstance(data, dict) else {"raw": data}), summary="User to group created.")


@chat.function(
    "list_branches",
    "List branches in the connected TalentLMS portal, with limit/offset pagination.",
    action_type="read", chain_callable=True, data_model=BranchList,
)
async def list_branches(ctx, params: ListUsersParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", "/branches", params={"limit": params.limit, "offset": params.offset})
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(BranchList(branches=_as_list(data, "branches"), total=data.get("total") if isinstance(data, dict) else None), summary="Branches listed.")


@chat.function(
    "get_branch",
    "Read one TalentLMS branch in full by id.",
    action_type="read", chain_callable=True, data_model=BranchDetail,
)
async def get_branch(ctx, params: BranchIdParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", f"/branches/{params.branch_id}")
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(BranchDetail(branch=data if isinstance(data, dict) else {"raw": data}), summary="Branch retrieved.")


@chat.function(
    "create_branch",
    "Create a new TalentLMS branch by name.",
    action_type="write", chain_callable=True, data_model=BranchWriteResult,
)
async def create_branch(ctx, params: CreateBranchParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "POST", "/branches", body={"name": params.name})
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(BranchWriteResult(ok=True, branch=data if isinstance(data, dict) else {"raw": data}), summary="Branch created.")


@chat.function(
    "list_branch_users",
    "List the users belonging to one TalentLMS branch.",
    action_type="read", chain_callable=True, data_model=UserList,
)
async def list_branch_users(ctx, params: BranchIdParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", f"/branches/{params.branch_id}/users")
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(UserList(users=_as_list(data, "users"), total=data.get("total") if isinstance(data, dict) else None), summary="Branch users listed.")
