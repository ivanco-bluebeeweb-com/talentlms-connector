"""Enrollment tools: enroll a user in a course, list a user's courses with
progress, and per-course completion detail."""
from __future__ import annotations

from imperal_sdk import ActionResult

import talentlms_client as tc
from app import chat
from handlers_connection import resolve_or_error
from schemas import (
    EnrollmentResult, EnrollUserParams, UserCoursesParams,
    UserCoursesResult, UserProgressParams, UserProgressResult,
)


@chat.function(
    "enroll_user_in_course",
    "Enroll an existing TalentLMS user into an existing course.",
    action_type="write", chain_callable=True, data_model=EnrollmentResult,
)
async def enroll_user_in_course(ctx, params: EnrollUserParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(
            conn, "POST", f"/users/{params.user_id}/courses",
            body={"course_id": params.course_id},
        )
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    return ActionResult.success(EnrollmentResult(
        ok=True, enrollment=data if isinstance(data, dict) else {"raw": data},
    ), summary="Enroll user in course done.")


@chat.function(
    "list_user_courses",
    "List the courses a TalentLMS user is enrolled in, with their progress/completion state.",
    action_type="read", chain_callable=True, data_model=UserCoursesResult,
)
async def list_user_courses(ctx, params: UserCoursesParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(conn, "GET", f"/users/{params.user_id}/courses")
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    if isinstance(data, dict):
        courses = data.get("data") or data.get("courses") or data.get("items") or []
        courses = courses if isinstance(courses, list) else []
    else:
        courses = data if isinstance(data, list) else []
    return ActionResult.success(UserCoursesResult(user_id=params.user_id, courses=courses), summary="User courses listed.")


@chat.function(
    "get_user_progress",
    "Read one user's completion/progress detail for one specific course.",
    action_type="read", chain_callable=True, data_model=UserProgressResult,
)
async def get_user_progress(ctx, params: UserProgressParams) -> ActionResult:
    conn, err = await resolve_or_error(ctx, params.connection_id)
    if err:
        return err
    try:
        data = await tc.request(
            conn, "GET", f"/users/{params.user_id}/courses/{params.course_id}",
        )
    except tc.TalentLMSError as exc:
        return ActionResult.error(exc.code, exc.message)
    progress = data if isinstance(data, dict) else {"raw": data}
    completed = bool(progress.get("completed") or progress.get("status") == "completed")
    return ActionResult.success(UserProgressResult(
        user_id=params.user_id, course_id=params.course_id,
        progress=progress, completed=completed,
    ), summary="User progress retrieved.")
