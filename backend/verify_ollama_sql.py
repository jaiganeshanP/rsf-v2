from app.database import SessionLocal
from sqlalchemy import text

with SessionLocal() as db:
    gf = db.execute(text("SELECT id, pixel_id, role_name, response_json->'provenance' as prov FROM generated_frameworks WHERE pixel_id = 'TEMP-FW-8F857C'")).fetchone()
    print("GeneratedFramework:", gf[0], gf[1], gf[2])
    print("Provenance:", gf[3])
    vrs = db.execute(text("SELECT count(id) FROM validated_role_skills WHERE framework_pixel_id = 'TEMP-FW-8F857C'")).scalar()
    print("ValidatedRoleSkills count:", vrs)
    slc = db.execute(text("SELECT count(slc.id) FROM skill_level_competencies slc JOIN validated_role_skills vrs ON slc.skill_id = vrs.skill_id WHERE vrs.framework_pixel_id = 'TEMP-FW-8F857C'")).scalar()
    print("SkillLevelCompetencies count:", slc)
    lr = db.execute(text("SELECT count(lr.id) FROM learning_resources lr JOIN validated_role_skills vrs ON lr.skill_id = vrs.skill_id WHERE vrs.framework_pixel_id = 'TEMP-FW-8F857C'")).scalar()
    print("LearningResources count:", lr)
