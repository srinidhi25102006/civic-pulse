from pydantic import BaseModel

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.dependencies import get_current_user_allow_pending
from app.models import AuditLog, User, UserRole
from app.schemas import Token, UserLogin, UserOut, UserRegister

router = APIRouter(prefix="/auth", tags=["auth"])


class ChangePassword(BaseModel):
    new_password: str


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


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: UserRegister, request: Request, db: Session = Depends(get_db)):
    # Role is ignored: register can ONLY create a citizen
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    user = User(
        full_name=data.full_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=UserRole.citizen,
    )
    db.add(user)
    db.flush()

    _audit_log(db, user.id, "user_registered", "users", user.id, request)

    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(data: UserLogin, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()

    if user is None or not verify_password(data.password, user.password_hash):
        # Same error for wrong email and wrong password
        _audit_log(db, None, "login_failed", "auth", 0, request)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not user.is_active:
        _audit_log(db, user.id, "login_inactive", "users", user.id, request)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "ACCOUNT_INACTIVE", "message": "Account is deactivated"},
        )

    token = create_access_token(user.id, user.role)

    _audit_log(db, user.id, "login_success", "users", user.id, request)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": UserOut.model_validate(user),
    }


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user_allow_pending)):
    return current_user


@router.post("/change-password")
def change_password(
    data: ChangePassword,
    current_user: User = Depends(get_current_user_allow_pending),
    db: Session = Depends(get_db),
    request: Request = None,
):
    # Validate the new password with the same rules as registration
    pw_bytes = data.new_password.encode("utf-8")
    if len(pw_bytes) < 8 or len(pw_bytes) > 72:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Password must be between 8 and 72 bytes",
        )
    has_letter = any(c.isalpha() for c in data.new_password)
    has_digit = any(c.isdigit() for c in data.new_password)
    if not has_letter or not has_digit:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Password must contain at least one letter and one digit",
        )

    current_user.password_hash = hash_password(data.new_password)
    current_user.must_change_password = False
    db.add(current_user)
    _audit_log(db, current_user.id, "password_changed", "users", current_user.id, request)
    db.commit()
    return {"message": "Password changed successfully"}
