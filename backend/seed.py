import bcrypt
from app.core.config import settings
from app.db.session import SessionLocal
import app.models.user as models
import app.models.departments as dept_models
import app.models.wards as ward_models
import app.models.categories as cat_models
import app.models.lead_assignments as lead_models


def _get_or_create_department(db, name, organisation):
    existing = db.query(dept_models.Department).filter_by(name=name).first()
    if existing:
        return existing
    obj = dept_models.Department(name=name, organisation=organisation)
    db.add(obj)
    db.flush()
    return obj


def _get_or_create_ward(db, ward_number, zone_number):
    existing = db.query(ward_models.Ward).filter_by(ward_number=ward_number).first()
    if existing:
        return existing
    obj = ward_models.Ward(ward_number=ward_number, zone_number=zone_number)
    db.add(obj)
    db.flush()
    return obj


def _get_or_create_category(db, name, department):
    existing = db.query(cat_models.Category).filter_by(name=name).first()
    if existing:
        return existing
    obj = cat_models.Category(name=name, department_id=department.id)
    db.add(obj)
    db.flush()
    return obj


def _get_or_create_user(db, email, full_name, password_hash, role, employee_id=None, is_active=True, must_change_password=False):
    existing = db.query(models.User).filter_by(email=email).first()
    if existing:
        return existing
    obj = models.User(
        full_name=full_name,
        email=email,
        password_hash=password_hash,
        role=role,
        employee_id=employee_id,
        is_active=is_active,
        must_change_password=must_change_password,
    )
    db.add(obj)
    db.flush()
    return obj


def _get_or_create_lead_assignment(db, lead_user_id, department_id, ward_id):
    existing = db.query(lead_models.LeadAssignment).filter_by(
        department_id=department_id, ward_id=ward_id
    ).first()
    if existing:
        return existing
    obj = lead_models.LeadAssignment(
        lead_user_id=lead_user_id,
        department_id=department_id,
        ward_id=ward_id,
    )
    db.add(obj)
    db.flush()
    return obj


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def seed():
    if not settings.SEED_ADMIN_PASSWORD or settings.SEED_ADMIN_PASSWORD.strip() == "":
        raise SystemExit("SEED_ADMIN_PASSWORD is missing or empty in .env")
    if not settings.SEED_USER_PASSWORD or settings.SEED_USER_PASSWORD.strip() == "":
        raise SystemExit("SEED_USER_PASSWORD is missing or empty in .env")
    if settings.SEED_ADMIN_PASSWORD == "example_admin_password_change_me":
        raise SystemExit("SEED_ADMIN_PASSWORD is still the example value — change it in .env")
    if settings.SEED_USER_PASSWORD == "example_user_password_change_me":
        raise SystemExit("SEED_USER_PASSWORD is still the example value — change it in .env")

    admin_hash = hash_password(settings.SEED_ADMIN_PASSWORD)
    user_hash = hash_password(settings.SEED_USER_PASSWORD)

    db = SessionLocal()
    try:
        # 1. Departments
        dept_roads = _get_or_create_department(db, "Roads", "GCC")
        dept_sanitation = _get_or_create_department(db, "Sanitation", "GCC")
        dept_drainage = _get_or_create_department(db, "Drainage", "GCC")
        dept_electricity = _get_or_create_department(db, "Electricity", "GCC")
        dept_water = _get_or_create_department(db, "Water and Sewage", "Metro Water")
        departments = [dept_roads, dept_sanitation, dept_drainage, dept_electricity, dept_water]

        # 2. Wards (156 to 167, zone 12)
        wards = []
        for n in range(156, 168):
            wards.append(_get_or_create_ward(db, str(n), 12))

        # 3. Categories (name -> department)
        cat_map = {
            "Pothole": dept_roads,
            "Broken footpath": dept_roads,
            "Garbage not collected": dept_sanitation,
            "Overflowing bin": dept_sanitation,
            "Illegal dumping": dept_sanitation,
            "Blocked storm drain": dept_drainage,
            "Water stagnation": dept_drainage,
            "Streetlight not working": dept_electricity,
            "Water supply problem": dept_water,
            "Sewage overflow": dept_water,
        }
        for name, department in cat_map.items():
            _get_or_create_category(db, name, department)

        # 4. Users
        admin = _get_or_create_user(
            db, "admin@civicpulse.example", "Sample Admin", admin_hash,
            models.UserRole.admin, employee_id="SAMPLE-ADM-001",
        )
        citizens = []
        for i in range(1, 4):
            citizens.append(_get_or_create_user(
                db, f"citizen{i}@example.com", f"Sample Citizen {i}", user_hash,
                models.UserRole.citizen,
            ))
        leads = []
        lead_names = [
            ("Sample Lead Roads", "SAMPLE-001", dept_roads),
            ("Sample Lead Sanitation", "SAMPLE-002", dept_sanitation),
            ("Sample Lead Drainage", "SAMPLE-003", dept_drainage),
            ("Sample Lead Electricity", "SAMPLE-004", dept_electricity),
            ("Sample Lead Water", "SAMPLE-005", dept_water),
        ]
        for name, emp_id, department in lead_names:
            leads.append(_get_or_create_user(
                db, f"lead.{department.name.lower().replace(' ', '')}@example.com",
                name, user_hash, models.UserRole.lead,
                employee_id=emp_id, must_change_password=True,
            ))

        db.commit()

        # 5. Lead assignments (each lead to their department for ALL 12 wards)
        for lead, (name, emp_id, department) in zip(leads, lead_names):
            for ward in wards:
                _get_or_create_lead_assignment(db, lead.id, department.id, ward.id)

        db.commit()

        # Report row counts
        print("Row counts after seeding:")
        print(f"  departments: {db.query(dept_models.Department).count()}")
        print(f"  wards: {db.query(ward_models.Ward).count()}")
        print(f"  categories: {db.query(cat_models.Category).count()}")
        print(f"  users: {db.query(models.User).count()}")
        print(f"  lead_assignments: {db.query(lead_models.LeadAssignment).count()}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
