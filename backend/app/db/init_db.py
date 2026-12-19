from app.db.session import Base, engine
import app.models.user
import app.models.departments
import app.models.wards
import app.models.categories
import app.models.lead_assignments
import app.models.audit_logs


def init_db():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database tables created successfully.")
