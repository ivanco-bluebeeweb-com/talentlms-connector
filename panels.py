"""Panel UI -- connect form + connection list, per ~/UI_INTERFACE_STANDARD.md:
form stretched full sidebar width, content stretched inside, setup text ONLY
in the help modal, "App settings" always LAST. DUI-correct kwargs:
ui.Button("Sign in with TalentLMS (SSO / OAuth)", variant="primary", size="sm", icon="login"),
ui.Divider(),
ui.Text("Or connect via API Key & Subdomain", variant="caption"),
ui.Input(param_name/placeholder), ui.Form(submit_label/defaults) -- the
deploy-proven signature (NetSuite lesson this session)."""
from __future__ import annotations

from imperal_sdk import ui

from app import ext
import handlers_connection as h


def _settings_button() -> ui.UINode:
    return ui.Button(
        "App settings", variant="secondary", size="sm", icon="settings", on_click=ui.Call("__panel__talentlms_settings"),
    )


def _help_modal() -> ui.UINode:
    return ui.Modal(
        trigger=ui.Button("How do I set this up?", variant="ghost", size="sm"),
        title="Connecting TalentLMS",
        children=[
            ui.Text(
                "1. In your TalentLMS portal, sign in as an Administrator and go to "
                "Account & Settings > Integrations > API.",
                variant="body",
            ),
            ui.Text(
                "2. Enable the API and copy the key it shows, then Save. Note: the API is available "
                "on paid TalentLMS plans (not on Free or Premium trial).",
                variant="body",
            ),
            ui.Text(
                "3. Your subdomain is the part before '.talentlms.com' in your portal URL. Paste it "
                "and the key here -- we verify them live before saving.",
                variant="body",
            ),
        ],
    )


def _connect_form() -> ui.UINode:
    return ui.Form(
        action="__tool__connect_talentlms",
        submit_label="Connect TalentLMS",
        children=[
            ui.Input(param_name="label", placeholder="e.g. Acme training portal"),
            ui.Input(param_name="subdomain", placeholder="e.g. acme (from acme.talentlms.com)"),
            ui.Input(param_name="api_key", placeholder="From Account & Settings > Integrations > API"),
        ],
    )


@ext.panel("talentlms_connect", title="TalentLMS", slot="left")
async def talentlms_connect(ctx) -> ui.UINode:
    conns = await h._load_connections(ctx)
    if not conns:
        return ui.Stack(direction="v", gap=3, children=[
            ui.Text("Connect your TalentLMS portal to manage learners, courses and enrollments.", variant="body"),
            _connect_form(),
            _help_modal(),
            _settings_button(),
        ])
    children: list[ui.UINode] = [
        ui.Text("Connected portals", variant="heading"),
    ]
    for c in conns:
        children.append(ui.Divider())
        children.append(ui.Stack(direction="v", gap=1, children=[
            ui.Text(c.get("label") or "TalentLMS", variant="body"),
            ui.Text(f"{c.get('subdomain', '')}.talentlms.com · key {h._mask(c.get('api_key', ''))}", variant="caption"),
        ]))
    children.append(ui.Divider())
    children.append(_settings_button())
    return ui.Stack(direction="v", gap=3, children=children)