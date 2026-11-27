from tests.test_org_and_admin_portals import portal_client, _login


def test_library_counts_archive_history_and_scope(portal_client):
    client, _ = portal_client
    headers = _login(client, "hr.finedge@rsf.local")
    result = client.get("/api/v1/skills", headers=headers)
    assert result.status_code == 200, result.text
    data = result.json()
    assert data["active_count"] == 60
    assert data["total"] == 60
    assert all(r["status"] == "Active" for r in data["items"])
    assert client.get("/api/v1/skills?q=Python%202", headers=headers).json()["total"] == 0
    rows = client.get("/api/v1/skills?q=Python%202&include_archived=true", headers=headers).json()["items"]
    assert len(rows) == 1
    row = rows[0]
    assert row["status"] == "Archived (all roles)"
    detail = client.get(f'/api/v1/skills/{row["id"]}', headers=headers).json()
    assert detail["definition"] == row["definition"]
    assert any(h["kind"].startswith("Archived") for h in detail["history"])
    assert all(m["pixel_id"].startswith("PX-") for m in detail["mappings"])
    assert client.get("/api/v1/skills?scope=organisation", headers=headers).json()["active_count"] == 36
    assert client.get("/api/v1/skills/export?format=xlsx", headers=headers).status_code == 200


def test_library_permissions_company_edit_and_version_history(portal_client):
    client, _ = portal_client
    hr = _login(client, "hr.finedge@rsf.local")
    employee = _login(client, "emp.finedge@rsf.local")
    assert client.get("/api/v1/skills", headers=employee).status_code == 403
    payload = dict(name="FinEdge Internal Policy", definition="An internal policy skill", category="Functional", skill_type="Functional", aliases=["FinEdge policy"])
    created = client.post("/api/v1/skills", headers=hr, json=payload)
    assert created.status_code == 200, created.text
    skill = created.json()
    assert skill["scope"] == "Company"
    assert skill["version"] == 1
    assert client.post("/api/v1/skills", headers=hr, json=payload).status_code == 409
    payload["definition"] = "Revised policy definition"
    edited = client.put(f'/api/v1/skills/{skill["id"]}', headers=hr, json=payload)
    assert edited.status_code == 200, edited.text
    assert edited.json()["version"] == 2
    assert any(h.get("before", {}).get("definition") == "An internal policy skill" for h in edited.json()["history"] if h.get("before"))
    global_skill = client.get("/api/v1/skills", headers=hr).json()["items"][0]
    assert client.put(f'/api/v1/skills/{global_skill["id"]}', headers=hr, json=payload).status_code == 403


def test_library_archive_restore_preserves_skill_and_history(portal_client):
    client, _ = portal_client
    hr = _login(client, "hr.finedge@rsf.local")
    employee = _login(client, "emp.finedge@rsf.local")
    payload = dict(
        name="Internal Incident Facilitation",
        definition="Facilitate internal incident reviews.",
        category="Functional",
        skill_type="Functional",
    )
    created = client.post("/api/v1/skills", headers=hr, json=payload)
    assert created.status_code == 200, created.text
    path = f'/api/v1/skills/{created.json()["id"]}'
    archive = {"archived": True}
    assert client.patch(f"{path}/archive", headers=employee, json=archive).status_code == 403

    active = client.get("/api/v1/skills", headers=hr).json()["items"][0]
    assert client.patch(f'/api/v1/skills/{active["id"]}/archive', headers=hr, json=archive).status_code == 403
    archived = client.patch(f"{path}/archive", headers=hr, json=archive)
    assert archived.status_code == 200, archived.text
    assert client.patch(f"{path}/archive", headers=hr, json=archive).status_code == 200

    payload["definition"] = "Lead internal incident reviews."
    edited = client.put(path, headers=hr, json=payload).json()
    assert edited["library_archived"] is True
    assert edited["status"] == "Archived"

    restored = client.patch(f"{path}/archive", headers=hr, json={"archived": False})
    assert restored.status_code == 200, restored.text
    detail = client.get(path, headers=hr).json()
    assert detail["library_archived"] is False
    assert detail["definition"] == payload["definition"]
    assert [event["kind"] for event in detail["history"]].count("archive") == 1
    assert any(event["kind"] == "restore" for event in detail["history"])
