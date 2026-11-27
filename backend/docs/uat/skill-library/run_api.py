"""Run the Skill Library UAT matrix against the dedicated PostgreSQL database."""
import csv
import hashlib
import io
import json
from pathlib import Path

from fastapi.testclient import TestClient
from openpyxl import Workbook, load_workbook
from sqlalchemy import text

from app.database import engine
from app.main import app
from app.seed_demo import DEMO_PASSWORD

assert engine.url.database == "rsf_uat" and engine.url.port == 55473
assert engine.url.host == "127.0.0.1" and engine.dialect.name == "postgresql"
client = TestClient(app, raise_server_exceptions=False)
base = "/api/v1/skills"
evidence = {}
current = None


def sql(query, **params):
    with engine.connect() as conn:
        return [dict(row) for row in conn.execute(text(query), params).mappings()]


def login(email):
    response = client.post("/api/v1/auth/login", json={"email": email, "password": DEMO_PASSWORD})
    response.raise_for_status()
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


hr = login("hr.finedge@rsf.local")
other = login("hr.medicore@rsf.local")
platform = login("platform@rsf.local")
employee = login("emp.finedge@rsf.local")


def call(method, path="", expected=200, actor=hr, **kwargs):
    response = client.request(method, base + path, headers=actor, **kwargs)
    try:
        body = response.json()
    except ValueError:
        body = {"content_type": response.headers.get("content-type"), "bytes": len(response.content)}
    entry = evidence[current]["api"]
    entry.append({"method": method, "path": path, "status": response.status_code, "body": body})
    assert response.status_code == expected, f"{method} {path}: {response.status_code}, expected {expected}"
    return response if "content_type" in body else body


def db(query, **params):
    rows = sql(query, **params)
    evidence[current]["database"].append({"query": query, "params": params, "rows": rows})
    return rows


def snapshot():
    result = {}
    for table in ("skills", "role_skill_mappings", "mapping_lifecycle_events", "employee_skill_assessments", "master_term_mappings"):
        rows = sql(f"SELECT row_to_json(t)::text AS row FROM {table} t ORDER BY 1")
        result[table] = {"rows": len(rows), "sha256": hashlib.sha256(json.dumps(rows).encode()).hexdigest()}
    return result


def protected_snapshot(baseline):
    result = {}
    for table in baseline:
        condition = "WHERE id NOT LIKE 'CS%'" if table == "skills" else ""
        rows = sql(f"SELECT row_to_json(t)::text AS row FROM {table} t {condition} ORDER BY 1")
        result[table] = {"rows": len(rows), "sha256": hashlib.sha256(json.dumps(rows).encode()).hexdigest()}
    return result


def case(number, steps, expected, action):
    global current
    current = f"SK{number:02}"
    item = evidence[current] = {"steps": steps, "expected": expected, "api": [], "database": []}
    try:
        item["actual"] = action() or "Assertions matched the expected result."
        item["status"] = "PASS"
    except (AssertionError, KeyError, IndexError) as exc:
        item["actual"] = str(exc) or "An assertion did not match the expected result."
        item["status"] = "FAIL"
    except Exception as exc:
        item["actual"] = f"{type(exc).__name__}: {exc}"
        item["status"] = "BLOCKED"
    print(current, item["status"], item["actual"], flush=True)


suffix = __import__("uuid").uuid4().hex[:8]
seed = snapshot()
protected = protected_snapshot(seed)
state = {}


def body(name, **fields):
    return {"name": name, "definition": "Disposable UAT definition", "category": "Functional",
            "skill_type": "Functional", **fields}


def lookup(text, actor=hr, **params):
    return call("GET", actor=actor, params={"include_archived": "true", "q": text, **params})["items"]


def get_id(key):
    return state[key]["id"]


def skill_row(sid):
    return db("SELECT s.id,s.name,s.definition,s.category,s.skill_type,m.company_id,m.version,m.details,i.normalized_name "
              "FROM skills s LEFT JOIN skill_library_metadata m ON m.skill_id=s.id "
              "LEFT JOIN skill_canonical_identities i ON i.skill_id=s.id WHERE s.id=:id", id=sid)


def audit(sid):
    return db("SELECT change_type,before_json,after_json FROM data_change_history WHERE entity_table='skills' "
              "AND entity_id=:id ORDER BY changed_at,id", id=sid)


def baseline():
    result = call("GET")
    assert result["active_count"] == result["total"] == 60
    assert len(db("SELECT id FROM skills WHERE id NOT LIKE 'CS%' ORDER BY id")) == 65
    return "60 active skills and 65 seeded skill definitions."


case(1, "List the default Skill Library as FinEdge HR", "60 active rows without archived rows", baseline)


def history():
    row, = lookup("Python 2")
    detail = call("GET", "/" + row["id"])
    assert row["status"] == "Archived (all roles)"
    assert any(h["kind"].startswith("Archived") for h in detail["history"])
    stored = db("SELECT pixel_id,company_id,lifecycle_status FROM role_skill_mappings WHERE skill_id=:id", id=row["id"])
    assert stored
    assert {m["pixel_id"] for m in detail["mappings"]} == {m["pixel_id"] for m in stored if m["company_id"] == "C001"}
    return f"{row['id']} retains its definition and only FinEdge mapping details are returned."


case(2, "Find Python 2 in Include Archived and open details", "Definition and archive history retained; mapping details tenant-scoped", history)


def create(key, actor, company, target=None, **fields):
    row = call("POST", actor=actor, params={"company_id": target} if target else None, json=body(f"UAT {key} {suffix}", **fields))
    state[key] = row
    stored, = skill_row(row["id"])
    assert stored["company_id"] == company and stored["version"] == 1
    assert call("GET", "/" + row["id"], actor=actor)["definition"] == row["definition"]
    return f"{row['scope']} skill {row['id']} persisted (version 1)."


case(3, "POST Create Skill as platform admin; reread by ID", "Global row with no company ID", lambda: create("global", platform, None))
def create_company():
    result = create("company", hr, "C001", aliases=[f"UAT lookup {suffix}"])
    create("targeted", platform, "C002", target="C002")
    call("POST", expected=403, params={"company_id": "C002"}, json=body(f"UAT forbidden tenant {suffix}"))
    call("POST", actor=platform, expected=404, params={"company_id": "missing"}, json=body(f"UAT unknown tenant {suffix}"))
    return result + " Platform-targeted creation stored C002; HR retargeting and invalid company denied."


case(4, "Create a company skill as FinEdge HR and as platform in a selected company", "C001 and C002 ownership; tenant cannot retarget", create_company)


def duplicate(name):
    canonical, = db("SELECT id,name FROM skills WHERE lower(name)='python'")
    actor = platform if name == "Python Programming" else hr
    matches = call("POST", "/validate-duplicate", actor=actor, json={"name": name})["matches"]
    assert canonical["id"] in {item["id"] for item in matches}, f"Canonical Python absent from {name!r} candidates."
    call("POST", expected=409, actor=actor, json=body(name))
    if name == "Python Programming":
        assert {item["id"]: item.get("match_type") for item in matches} == {canonical["id"]: "possible"}
        content = b"name,definition,category,skill_type\nPython Programming,Similar,Functional,Functional\n"
        preview = call("POST", "/import", actor=actor, files={"file": ("possible.csv", content)})
        assert preview["error_rows"] == 1 and "Possible duplicate" in preview["errors"][0]["error"]
        call("POST", f"/import/{preview['batch_uid']}/confirm", actor=actor, expected=409)
        variant = call("POST", actor=actor, json=body(name, distinct_reason="UAT acknowledgement of a possible duplicate"))
        assert variant["id"] != canonical["id"]
        skill_row(variant["id"])
        updated = call("PUT", "/" + variant["id"], actor=actor, json=body(name, definition="Updated without renaming"))
        assert updated["definition"] == "Updated without renaming"
    return f"{name!r} resolved to {canonical['id']} and create returned 409."


for number, name in enumerate(("Python", "python", "  PYTHON  ", "py", "Python Programming"), 5):
    case(number, f"Validate and attempt to create {name!r}", "Existing Python ID is suggested and unacknowledged duplicate is rejected", lambda name=name: duplicate(name))


def edit():
    sid = get_id("company")
    row = call("PUT", "/" + sid, json=body(state["company"]["name"], definition="UAT revised definition", aliases=state["company"]["aliases"]))
    assert row["version"] == 2
    assert skill_row(sid)[0]["definition"] == "UAT revised definition"
    assert [e["change_type"] for e in audit(sid)] == ["create", "update"]
    return f"Definition updated on {sid}; audit has create and update."


case(10, "Edit the company skill and inspect its audit history", "Same ID, version increment, original and revised values in audit", edit)


def archive(archived):
    sid = get_id("company")
    result = call("PATCH", f"/{sid}/archive", json={"archived": archived})
    assert result["library_archived"] is archived
    row = call("GET", "/" + sid)
    assert row["library_archived"] is archived
    assert lookup(row["name"])[0]["id"] == sid
    assert skill_row(sid)[0]["details"].get("library_archived", False) is archived
    assert audit(sid)[-1]["change_type"] == ("archive" if archived else "restore")
    return f"{sid}: library_archived={archived}, status={row['status']}; audit retained."


case(11, "Archive the disposable company skill and reread", "Soft archive persists, same ID remains visible under Include Archived", lambda: archive(True))
case(12, "Restore the same skill and reread", "Archive flag clears, ID and audit remain", lambda: archive(False))


def active_archive():
    row = call("GET", actor=platform)["items"][0]
    call("PATCH", "/" + row["id"] + "/archive", actor=platform, expected=409, json={"archived": True})
    assert db("SELECT pixel_id FROM role_skill_mappings WHERE skill_id=:id AND lifecycle_status='Active'", id=row["id"])
    return "Archive refused with 409 while active Pixel IDs reference the skill."


case(13, "Attempt to archive a seeded skill with active mappings", "409 with existing mappings preserved", active_archive)


def search(query):
    row, = lookup(query)
    assert row["id"] == get_id("company")
    skill_row(row["id"])
    return f"Search returned {row['id']}."


case(14, "Search for the company skill by name", "One matching company skill", lambda: search(state["company"]["name"].lower()))
case(15, "Search by its custom alias", "Same canonical skill ID", lambda: search(f"UAT lookup {suffix}"))


def filter_rows():
    rows = lookup("UAT", category="Functional", skill_type="Functional")
    assert {get_id("global"), get_id("company")} <= {r["id"] for r in rows}
    assert all(r["category"] == r["skill_type"] == "Functional" for r in rows)
    assert not lookup(state["company"]["name"], category="Nonmatching", skill_type="Functional")
    skill_row(get_id("company"))
    return "Combined category/type filters returned matching rows only."


case(16, "Apply combined category and type filters and a nonmatching filter", "Only requested category/type; nonmatch is empty", filter_rows)


def scope():
    assert lookup(state["global"]["name"], other)[0]["scope"] == "Global"
    assert lookup(state["company"]["name"], hr, scope="organisation")[0]["scope"] == "Company"
    assert lookup(state["company"]["name"], platform)[0]["scope"] == "Company"
    assert not lookup(state["company"]["name"], other)
    skill_row(get_id("company"))
    skill_row(get_id("global"))
    return "Global visible across tenants; FinEdge company record hidden from MediCore."


case(17, "Compare platform, FinEdge and MediCore lists in both scopes", "Global shared; company record visible only to owning tenant and platform", scope)


def isolation():
    sid = get_id("company")
    call("GET", "/" + sid, actor=other, expected=404)
    call("PATCH", "/" + sid + "/archive", actor=other, expected=404, json={"archived": True})
    call("PUT", "/" + sid, actor=other, expected=404, json=body("UAT cross-tenant attempted edit"))
    result = call("POST", "/validate-duplicate", actor=other, json={"name": state["company"]["name"]})
    assert result["matches"] == []
    assert skill_row(sid)[0]["company_id"] == "C001"
    return "Foreign tenant cannot read, discover, edit or archive the company skill."


case(18, "Probe direct detail, update, archive and duplicate lookups from MediCore", "404 on foreign IDs and zero duplicate candidates", isolation)


def permissions():
    call("GET", actor=employee, expected=403)
    call("POST", actor=employee, expected=403, json=body("UAT denied"))
    call("GET", actor={}, expected=401)
    call("PUT", "/" + get_id("global"), expected=403, json=body("UAT forbidden global edit"))
    assert db("SELECT name FROM skills WHERE id=:id", id=get_id("global"))[0]["name"] == state["global"]["name"]
    return "Employee denied read/write; anonymous denied; HR cannot modify global skill."


case(19, "Test anonymous, employee and HR permissions", "401 or 403 as appropriate", permissions)


def validate_fields():
    for fields in ({"category": "  "}, {"skill_type": ""}, {"skill_type": "x" * 129}, {"review_date": "2026-02-30"}):
        payload = body(f"UAT invalid {suffix}", **fields)
        call("POST", expected=422, json=payload)
    assert not db("SELECT id FROM skills WHERE name=:name", name=f"UAT invalid {suffix}")
    return "Blank/overlength classification and invalid calendar date rejected without writes."


case(20, "Submit blank category, blank/overlength type and invalid date", "422 with no inserted skill", validate_fields)


def metadata():
    fields = {"parent_skill_id": get_id("global"), "related_skills": [get_id("company"), get_id("company")],
              "assessment_criteria": "Demonstrate a repeatable check", "proficiency_definitions": "L1 runs the check",
              "source": "UAT fixture", "review_date": "2027-02-20"}
    create("metadata", hr, "C001", **fields)
    row = call("GET", "/" + get_id("metadata"))
    fields["related_skills"] = [get_id("company")]
    assert all(row[key] == val for key, val in fields.items())
    assert all(skill_row(row["id"])[0]["details"][key] == val for key, val in fields.items())
    return "Parent, deduplicated related IDs, assessment criteria, proficiency, source and date persisted."


case(21, "Create and reread populated skill metadata", "All supplied fields persisted and duplicate related IDs collapsed", metadata)


def invalid_relationships():
    parent = get_id("global")
    company = get_id("company")
    child = get_id("metadata")
    for fields in ({"parent_skill_id": "missing"}, {"related_skills": ["missing"]}, {"parent_skill_id": child}):
        call("PUT", "/" + child, expected=400, json=body(state["metadata"]["name"], **fields))
    call("PUT", "/" + parent, actor=platform, expected=400, json=body(state["global"]["name"], parent_skill_id=child))
    call("PUT", "/" + child, json=body(state["metadata"]["name"], parent_skill_id=company))
    call("PUT", "/" + company, expected=400, json=body(state["company"]["name"], parent_skill_id=child))
    call("PUT", "/" + child, json=body(state["metadata"]["name"], parent_skill_id=parent))
    call("POST", actor=other, expected=400, json=body(f"UAT foreign parent {suffix}", parent_skill_id=child))
    assert skill_row(child)[0]["details"]["parent_skill_id"] == parent
    return "Unknown, self, cyclical and foreign-tenant references rejected."


case(22, "Attempt unknown, self, cyclical and tenant-invisible skill relationships", "400; original parent remains", invalid_relationships)


def do_import(fmt):
    name = f"UAT import {fmt} {suffix}"
    data = [["name", "definition", "category", "skill_type"], [name, "Disposable import", "Functional", "Functional"],
            ["  PYTHON  ", "Must preserve canonical Python", "Functional", "Functional"]]
    if fmt == "csv":
        stream = io.StringIO()
        csv.writer(stream).writerows(data)
        content = stream.getvalue().encode()
    else:
        stream = io.BytesIO()
        book = Workbook()
        for row in data:
            book.active.append(row)
        book.save(stream)
        content = stream.getvalue()
    preview = call("POST", "/import", files={"file": (f"uat.{fmt}", content)})
    assert preview["valid_rows"] == preview["duplicate_rows"] == 1
    assert not db("SELECT id FROM skills WHERE name=:name", name=name)
    path = f"/import/{preview['batch_uid']}"
    call("POST", path + "/confirm", actor=other, expected=404)
    confirmed = call("POST", path + "/confirm")
    assert confirmed["imported"] == 1
    sid, = confirmed["ids"]
    assert skill_row(sid)[0]["company_id"] == "C001"
    assert call("GET", "/" + sid)["name"] == name
    call("POST", path + "/confirm", expected=409)
    state[fmt] = (path, sid)
    return f"Preview made no skill writes, reused Python, and confirmation inserted {sid} once."


case(23, "Preview and confirm CSV with a new skill and Python duplicate", "One insert, canonical reused; tenant and retry protected", lambda: do_import("csv"))
case(24, "Preview and confirm XLSX with a new skill and Python duplicate", "One insert, canonical reused; tenant and retry protected", lambda: do_import("xlsx"))


def export(fmt):
    response = call("GET", "/export", params={"format": fmt, "q": state["company"]["name"], "include_archived": "true"})
    if fmt == "csv":
        rows = list(csv.DictReader(io.StringIO(response.text)))
    else:
        wb = load_workbook(io.BytesIO(response.content), read_only=True)
        headings, *raw = wb.active.values
        rows = [dict(zip(headings, values)) for values in raw]
        wb.close()
    row, = rows
    assert row["id"] == get_id("company")
    assert row["definition"] == skill_row(row["id"])[0]["definition"]
    return f"Parsed downloaded {fmt.upper()} and reconciled its row with PostgreSQL."


case(25, "Export filtered CSV and parse contents", "One matching row with stable ID and revised definition", lambda: export("csv"))
case(26, "Export filtered Excel and parse workbook", "One matching row with stable ID and revised definition", lambda: export("xlsx"))


def rollback():
    for fmt in ("csv", "xlsx"):
        path, sid = state[fmt]
        assert call("POST", path + "/rollback")["removed"] == 1
        call("GET", "/" + sid, expected=404)
        assert skill_row(sid) == []
        assert audit(sid)[-1]["change_type"] == "import_rollback"
    return "Both unreferenced imported records removed; rollback audit retained."


case(27, "Roll back both imports and verify database and audit", "Only disposable skills removed; rollback remains auditable", rollback)


def preserve():
    final = protected_snapshot(seed)
    evidence[current]["database"].append({"protected_before": protected, "protected_after": final})
    assert protected == final
    return "Seed skill definitions/IDs, Pixel rows, mapping lifecycle events, assessment rows and master aliases matched SHA-256 before and after."


case(28, "Compare protected PostgreSQL rows before and after mutations", "Counts and row fingerprints identical", preserve)
import os
output = Path(os.environ.get("UAT_API_EVIDENCE", Path(__file__).with_name("api-evidence.json")))
output.write_text(json.dumps(evidence, indent=2, default=str) + "\n")
raise SystemExit(any(item["status"] != "PASS" for item in evidence.values()))
