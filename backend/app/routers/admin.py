from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import get_db
from app.dependencies import get_current_user, require_role
from app.models import AuditLog, LeadAssignment, User, UserRole
from app.schemas import (
    AssignmentUpdate,
    LeadCreate,
    UserOut,
)

router = APIRouter(prefix="/admin", tags=["admin"])


def _audit_log(db: Session, user_id: int | None, action: str, entity_type: str, entity_id: int, request: Request):
    db.add(
        AuditLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            ip_address=request.client.host if request.client else None,
        )
    )
    db.commit()


@router.get("/ping")
def admin_ping(current_user: User = Depends(require_role("admin"))):
    return {"message": "pong", "admin": current_user.email}


@router.post("/leads", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_lead(
    data: LeadCreate,
    request: Request,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    # Email must be unique
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    # Department must exist
    from app.models import Department, Ward

    department = db.query(Department).filter(Department.id == data.department_id).first()
    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found",
        )

    # Ward must exist
    ward = db.query(Ward).filter(Ward.id == data.ward_id).first()
    if ward is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ward not found",
        )

    # Create the lead user
    lead = User(
        full_name=data.full_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=UserRole.lead,
        employee_id=data.employee_id,
        is_active=True,
        must_change_password=True,
    )
    db.add(lead)
    db.flush()

    # Create lead assignment
    assignment = LeadAssignment(
        lead_user_id=lead.id,
        department_id=data.department_id,
        ward_id=data.ward_id,
    )
    db.add(assignment)

    _audit_log(db, current_user.id, "lead_created", "users", lead.id, request)

    db.commit()
    db.refresh(lead)
    return lead


@router.get("/users", response_model=list[UserOut])
def list_users(
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.id).all()
    return users


@router.patch("/users/{user_id}/deactivate")
def deactivate_user(
    user_id: int,
    request: Request,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    user.is_active = False
    db.add(user)
    _audit_log(db, current_user.id, "user_deactivated", "users", user_id, request)
    db.commit()
    return {"message": f"User {user_id} deactivated"}


@router.patch("/assignments/{assignment_id}")
def reassign_lead(
    assignment_id: int,
    data: AssignmentUpdate,
    request: Request,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    # Find the assignment
    assignment = (
        db.query(LeadAssignment).filter(LeadAssignment.id == assignment_id).first()
    )
    if assignment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found",
        )

    # The new lead must exist, be active, and be a lead
    new_lead = db.query(User).filter(User.id == data.lead_user_id).first()
    if new_lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead user not found",
        )
    if not new_lead.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Lead user is not active",
        )
    if new_lead.role != UserRole.lead:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not a lead",
        )

    # The new lead must be assigned to the same department
    existing_assignment = (
        db.query(LeadAssignment)
        .filter(
            LeadAssignment.lead_user_id == data.lead_user_id,
            LeadAssignment.department_id == assignment.department_id,
        )
        .first()
    )
    if existing_assignment is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Lead is not assigned to this department",
        )

    assignment.lead_user_id = data.lead_user_id
    db.add(assignment)
    _audit_log(
        db,
        current_user.id,
        "lead_reassigned",
        "lead_assignments",
        assignment_id,
        request,
    )
    db.commit()
    return {"message": f"Assignment {assignment_id} reassigned to lead {data.lead_user_id}"}
