"""Pydantic schemas for every TalentLMS Connector tool (V17/V18/V23)."""
from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------- params ----

class ConnectTalentlmsParams(BaseModel):
    label: str = Field(default="", description="A friendly name for this portal, e.g. 'Acme training portal'.")
    subdomain: str = Field(description="TalentLMS portal subdomain, e.g. 'acme' (from acme.talentlms.com).")
    api_key: str = Field(description="API key from Account & Settings > Integrations > API.")


class ConnectionIdParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")


class ListUsersParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    limit: int = Field(default=50, ge=1, le=500, description="Max users to return (1-500).")
    offset: int = Field(default=0, ge=0, description="Skip this many users (pagination).")
    query: str = Field(default="", description="Optional name/email fragment filter.")


class GetUserParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    user_id: str = Field(description="TalentLMS user id.")


class CreateUserParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    email: str = Field(description="User's email address.")
    first_name: str = Field(description="User's first name.")
    last_name: str = Field(description="User's last name.")
    login: str = Field(description="User's login name.")
    password: str = Field(description="Initial password.")


class UpdateUserParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    user_id: str = Field(description="TalentLMS user id to update.")
    fields_json: str = Field(description="JSON object of exact TalentLMS fields to change; only given fields change.")


class DeleteUserParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    user_id: str = Field(description="TalentLMS user id to delete.")


class ListCoursesParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    limit: int = Field(default=50, ge=1, le=500, description="Max courses to return (1-500).")
    offset: int = Field(default=0, ge=0, description="Skip this many courses (pagination).")


class GetCourseParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    course_id: str = Field(description="TalentLMS course id.")


class CreateCourseParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    name: str = Field(description="Course name.")
    description: str = Field(default="", description="Optional course description.")
    category_id: str = Field(default="", description="Optional category id to file the course under.")


class CreateCategoryParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    name: str = Field(description="Category name.")
    parent_category_id: str = Field(default="", description="Optional parent category id.")


class GroupIdParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    group_id: str = Field(description="TalentLMS group id.")


class CreateGroupParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    name: str = Field(description="Group name.")
    description: str = Field(default="", description="Optional group description.")


class AddUserToGroupParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    group_id: str = Field(description="TalentLMS group id.")
    user_id: str = Field(description="TalentLMS user id to add.")


class BranchIdParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    branch_id: str = Field(description="TalentLMS branch id.")


class CreateBranchParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    name: str = Field(description="Branch name.")
    description: str = Field(default="", description="Optional branch description.")


class EnrollUserParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    user_id: str = Field(description="TalentLMS user id to enroll.")
    course_id: str = Field(description="TalentLMS course id to enroll into.")


class UserCoursesParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    user_id: str = Field(description="TalentLMS user id whose courses/progress to list.")


class UserProgressParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    user_id: str = Field(description="TalentLMS user id.")
    course_id: str = Field(description="TalentLMS course id.")


class InactiveLearnersParams(BaseModel):
    connection_id: str = Field(default="", description="Saved connection id; empty uses the most recent connection.")
    days: int = Field(default=30, ge=1, le=365, description="Flag learners with no activity for at least this many days.")


# ---------------------------------------------------------------- results ----

class ConnectionRecord(BaseModel):
    id: str
    label: str
    subdomain: str
    masked_key: str


class ConnectTalentlmsResult(BaseModel):
    connection: ConnectionRecord
    verified: bool


class ConnectionList(BaseModel):
    connections: list[ConnectionRecord]


class DeleteResult(BaseModel):
    deleted: bool
    message: str


class UserList(BaseModel):
    users: list[dict[str, Any]]
    total: Optional[int] = None


class UserDetail(BaseModel):
    user: dict[str, Any]


class UserWriteResult(BaseModel):
    ok: bool
    user: dict[str, Any]


class CourseList(BaseModel):
    courses: list[dict[str, Any]]
    total: Optional[int] = None


class CourseDetail(BaseModel):
    course: dict[str, Any]


class CourseWriteResult(BaseModel):
    ok: bool
    course: dict[str, Any]


class CategoryList(BaseModel):
    categories: list[dict[str, Any]]


class CategoryWriteResult(BaseModel):
    ok: bool
    category: dict[str, Any]


class GroupList(BaseModel):
    groups: list[dict[str, Any]]


class GroupDetail(BaseModel):
    group: dict[str, Any]


class GroupWriteResult(BaseModel):
    ok: bool
    group: dict[str, Any]


class BranchList(BaseModel):
    branches: list[dict[str, Any]]


class BranchDetail(BaseModel):
    branch: dict[str, Any]


class BranchWriteResult(BaseModel):
    ok: bool
    branch: dict[str, Any]


class EnrollmentResult(BaseModel):
    ok: bool
    enrollment: dict[str, Any]


class UserCoursesResult(BaseModel):
    courses: list[dict[str, Any]]


class UserProgressResult(BaseModel):
    progress: dict[str, Any]


class TrainingOverviewReport(BaseModel):
    label: str
    subdomain: str
    users: int
    courses: int
    groups: int
    branches: int
    notes: list[str] = []


class InactiveLearnersReport(BaseModel):
    days_threshold: int
    inactive_count: int
    learners: list[dict[str, Any]]
    notes: list[str] = []
