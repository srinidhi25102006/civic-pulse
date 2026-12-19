from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class LeadAssignment(Base):
    __tablename__ = "lead_assignments"

    __table_args__ = (
        UniqueConstraint(
            "department_id",
            "ward_id",
            name="uq_lead_department_ward",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    lead_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id"), nullable=False
    )
    ward_id: Mapped[int] = mapped_column(ForeignKey("wards.id"), nullable=False)

    lead: Mapped["User"] = relationship(back_populates="lead_assignments")
    department: Mapped["Department"] = relationship(back_populates="lead_assignments")
    ward: Mapped["Ward"] = relationship(back_populates="lead_assignments")
