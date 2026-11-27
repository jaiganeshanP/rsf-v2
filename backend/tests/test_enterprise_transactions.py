"""Enterprise Atomic Transactions & Batch Rollback Tests (TC21 / Capability 3)."""
import pytest
from app.database import SessionLocal
from app.models import Skill, User
from app.services.skill_import import preview, confirm


def test_tc21_atomic_multi_record_import_rollback():
    """TC21: Verify atomic transaction rollback when an import batch contains invalid records."""
    # Build CSV content with 10 valid skills and 1 malformed skill
    csv_rows = ["name,category,type,definition"]
    for i in range(1, 11):
        csv_rows.append(f"AtomicValidSkill_{i:02d},Technical,Technical,Valid definition for skill {i:02d}")
    # 1 malformed skill with missing name and invalid level
    csv_rows.append(",,InvalidType,")
    csv_content = "\n".join(csv_rows).encode("utf-8")

    with SessionLocal() as db:
        # Mock HR Admin user
        hr_user = db.query(User).filter(User.role.in_(["hr_admin", "admin", "super_admin"])).first()
        assert hr_user is not None, "HR admin user must exist in seed"

        # 1. Preview import batch
        prev_result = preview(
            db=db,
            user=hr_user,
            content=csv_content,
            filename="atomic_test_skills.csv",
        )
        assert prev_result["status"] == "PREVIEW"
        assert prev_result["error_rows"] > 0, "Malformed row must be flagged as error"

        batch_uid = prev_result["batch_uid"]

        # 2. Attempt batch commit
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            confirm(db=db, user=hr_user, uid=batch_uid)

        assert exc_info.value.status_code == 409
        assert "Resolve all import errors before confirming" in exc_info.value.detail

        # 3. Verify database state: 0 of the 10 valid skills committed
        for i in range(1, 11):
            s_name = f"AtomicValidSkill_{i:02d}"
            found = db.query(Skill).filter(Skill.name == s_name).first()
            assert found is None, f"Skill '{s_name}' should not have been committed to database"
