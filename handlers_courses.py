"""Course + category tools: list/get/create courses, list/create categories."""
from __future__ import annotations

from imperal_sdk import ActionResult

import talentlms_client as tc
from app import chat
from handlers_connection import resolve_or_error
from schemas import (
    CategoryList, CategoryWriteResult, CourseDetail, CourseList,
    CourseWriteResult, CreateCategoryParams, CreateCourseParams,
    GetCourseParams, ListCoursesParams, ListUsersParams,
)


def _as_list(data, key: str) -> list:
    if isinstance(data, dict):
        items = data.get("data") or data.get(key) or data.get("items") or []
        return items if isinstance(items, list) else []
    return data if isinstance(data, list) else []


@chat.function(
    "list_courses",
    "List courses in the connected TalentLMS portal, with limit/offset pagination.",
    action_type="read", chain_callable=True, data_model=CourseList,
)
async def list_courses(ctx, params: ListCoursesParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", "/courses", params={"limit": params.limit, "offset": params.offset})
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    courses = _as_list(data, "courses")
    total = data.get("total") if isinstance(data, dict) else None
    return ActionResult.success(CourseList(courses=courses, total=total), summary="Courses listed.")


@chat.function(
    "get_course",
    "Read one TalentLMS course in full by id (including its content structure where the API exposes it).",
    action_type="read", chain_callable=True, data_model=CourseDetail,
)
async def get_course(ctx, params: GetCourseParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", f"/courses/{params.course_id}")
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(CourseDetail(course=data if isinstance(data, dict) else {"raw": data}), summary="Course retrieved.")


@chat.function(
    "create_course",
    "Create a new TalentLMS course with a name, optional description and optional category.",
    action_type="write", chain_callable=True, data_model=CourseWriteResult,
)
async def create_course(ctx, params: CreateCourseParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    body: dict = {"name": params.name}
    if params.description.strip():
        body["description"] = params.description
    if params.category_id.strip():
        body["category_id"] = params.category_id.strip()
    try:
        data = await tc.request(conn, "POST", "/courses", body=body)
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(CourseWriteResult(ok=True, course=data if isinstance(data, dict) else {"raw": data}), summary="Course created.")


@chat.function(
    "list_categories",
    "List course categories configured in the connected TalentLMS portal.",
    action_type="read", chain_callable=True, data_model=CategoryList,
)
async def list_categories(ctx, params: ListUsersParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", "/categories")
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(CategoryList(categories=_as_list(data, "categories")), summary="Categories listed.")


@chat.function(
    "create_category",
    "Create a new course category in the connected TalentLMS portal, optionally nested under a parent.",
    action_type="write", chain_callable=True, data_model=CategoryWriteResult,
)
async def create_category(ctx, params: CreateCategoryParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    body: dict = {"name": params.name}
    if params.parent_category_id.strip():
        body["parent_category_id"] = params.parent_category_id.strip()
    try:
        data = await tc.request(conn, "POST", "/categories", body=body)
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(CategoryWriteResult(ok=True, category=data if isinstance(data, dict) else {"raw": data}), summary="Category created.")
