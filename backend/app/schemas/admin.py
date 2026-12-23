from pydantic import BaseModel, EmailStr, field_validator


class LeadCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    employee_id: str | None = None
    department_id: int
    ward_id: int

    @field_validator("full_name")
    @classmethod
    def trim_full_name(cls, v: str) -> str:
        return v.strip()

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        pw_bytes = v.encode("utf-8")
        if len(pw_bytes) < 8 or len(pw_bytes) > 72:
            raise ValueError("Password must be between 8 and 72 bytes")
        has_letter = any(c.isalpha() for c in v)
        has_digit = any(c.isdigit() for c in v)
        if not has_letter or not has_digit:
            raise ValueError("Password must contain at least one letter and one digit")
        return v


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    employee_id: str | None = None
    is_active: bool
    must_change_password: bool

    class Config:
        from_attributes = True


class AssignmentUpdate(BaseModel):
    lead_user_id: int
