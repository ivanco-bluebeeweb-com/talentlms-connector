"""App settings panel (center slot): connection management -- disconnect lives
here ONLY (never in the sidebar), plus read-only saved-connection metadata
(never secret values). DUI-correct: ui.Form submit_label/defaults."""
from __future__ import annotations

from imperal_sdk import ui

from app import ext
import handlers_connection as h


@ext.panel("talentlms_settings", title="TalentLMS settings", slot="center")
async def talentlms_settings(ctx) -> ui.UINode:
    conns = await h._load_connections(ctx)
    if not conns:
        return ui.Stack(direction="v", gap=3, children=[
            ui.Text("No TalentLMS connections saved yet.", variant="body"),
            ui.Text("Use the left panel to connect a portal first.", variant="caption"),
        ])

    children: list[ui.UINode] = [
        ui.Text("Saved connections", variant="heading"),
        ui.Text("Secret values are never shown here.", variant="caption"),
    ]
    for c in conns:
        children.append(ui.Divider())
        children.append(ui.Stack(direction="v", gap=1, children=[
            ui.Text(c.get("label") or "TalentLMS", variant="body"),
            ui.Text(f"{c.get('subdomain', '')}.talentlms.com · key {h._mask(c.get('api_key', ''))}", variant="caption"),
        ]))
        children.append(ui.Form(
            action="__tool__disconnect_talentlms",
            submit_label="Disconnect this portal",
            defaults={"connection_id": c.get("id", "")},
            children=[
                ui.Text("This removes the saved API key from Imperal only.", variant="caption"),
            ],
        ))
    return ui.Stack(direction="v", gap=3, children=children)


@ext.panel("talentlms_secrets", title="TalentLMS secrets", slot="right")
async def talentlms_secrets(ctx) -> ui.UINode:
    conns = await h._load_connections(ctx)
    return ui.Stack(direction="v", gap=3, children=[
        ui.Text("Secret storage", variant="heading"),
        ui.Text(f"{len(conns)} saved connection(s) in the 'talentlms_connections' secret slot.", variant="body"),
        ui.Text("API keys are stored encrypted and are never displayed back.", variant="caption"),
    ])
