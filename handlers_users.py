"""User tools: list/get/create/update/delete TalentLMS users."""
from __future__ import annotations

import json

from imperal_sdk import ActionResult

import talentlms_client as tc
from app import chat
from handlers_connection import resolve_or_error
from schemas import (
    CreateUserParams, DeleteResult, DeleteUserParams, GetUserParams,
    ListUsersParams, UpdateUserParams, UserDetail, UserList, UserWriteResult,
)


def _as_list(data) -> tuple[list, int | None]:
    if isinstance(data, dict):
        items = data.get("data") or data.get("users") or data.get("items") or []
        total = data.get("total") or data.get("totalResults")
        return (items if isinstance(items, list) else []), total
    return (data if isinstance(data, list) else []), None


@chat.function(
    "list_users",
    "List users in the connected TalentLMS portal, with limit/offset pagination and an optional name/email filter.",
    action_type="read", chain_callable=True, data_model=UserList,
)
async def list_users(ctx, params: ListUsersParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    query = {"limit": params.limit, "offset": params.offset}
    if params.query.strip():
        query["search"] = params.query.strip()
    try:
        data = await tc.request(conn, "GET", "/users", params=query)
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    users, total = _as_list(data)
    return ActionResult.success(UserList(users=users, total=total), summary="Users listed.")


@chat.function(
    "get_user",
    "Read one TalentLMS user in full by id.",
    action_type="read", chain_callable=True, data_model=UserDetail,
)
async def get_user(ctx, params: GetUserParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", f"/users/{params.user_id}")
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(UserDetail(user=data if isinstance(data, dict) else {"raw": data}), summary="User retrieved.")


@chat.function(
    "create_user",
    "Create a new TalentLMS user with email, name, login and an initial password.",
    action_type="write", chain_callable=True, data_model=UserWriteResult,
)
async def create_user(ctx, params: CreateUserParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    body = {
        "email": params.email, "first_name": params.first_name,
        "last_name": params.last_name, "login": params.login,
        "password": params.password,
    }
    try:
        data = await tc.request(conn, "POST", "/users", body=body)
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(UserWriteResult(ok=True, user=data if isinstance(data, dict) else {"raw": data}), summary="User created.")


@chat.function(
    "update_user",
    "Update selected fields of an existing TalentLMS user (PATCH). Only the fields in fields_json change.",
    action_type="write", chain_callable=True, data_model=UserWriteResult,
)
async def update_user(ctx, params: UpdateUserParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        fields = json.loads(params.fields_json)
    except ValueError:
        return ActionResult.error(tc.TL_VALIDATION, "fields_json is not valid JSON.")
    if not isinstance(fields, dict):
        return ActionResult.error(tc.TL_VALIDATION, "fields_json must be a JSON object.")
    try:
        data = await tc.request(conn, "PATCH", f"/users/{params.user_id}", body=fields)
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(UserWriteResult(ok=True, user=data if isinstance(data, dict) else {"raw": data}), summary="User updated.")


@chat.function(
    "delete_user",
    "Permanently delete a TalentLMS user by id. Cannot be undone.",
    action_type="destructive", chain_callable=True, data_model=DeleteResult,
)
async def delete_user(ctx, params: DeleteUserParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        await tc.request(conn, "DELETE", f"/users/{params.user_id}")
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(DeleteResult(deleted=True, message=f"User {params.user_id} deleted."), summary="User deleted.")
