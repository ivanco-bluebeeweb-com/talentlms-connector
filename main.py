"""Entrypoint for the web-kernel and CLI tools (imperal validate/build)."""

import os
import sys

_EXT_DIR = os.path.dirname(os.path.abspath(__file__))
if _EXT_DIR not in sys.path:
    sys.path.insert(0, _EXT_DIR)

_LOCAL = (
    "app", "schemas", "talentlms_client",
    "handlers_connection", "handlers_users", "handlers_courses",
    "handlers_org", "handlers_enrollments", "handlers_reports",
    "panels", "panels_settings",
)
for _mod in _LOCAL:
    sys.modules.pop(_mod, None)

from app import ext, chat  # noqa: E402,F401
import handlers_connection  # noqa: E402,F401
import handlers_users  # noqa: E402,F401
import handlers_courses  # noqa: E402,F401
import handlers_org  # noqa: E402,F401
import handlers_enrollments  # noqa: E402,F401
import handlers_reports  # noqa: E402,F401
import panels  # noqa: E402,F401
import panels_settings  # noqa: E402,F401
