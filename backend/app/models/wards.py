from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Ward(Base):
    __tablename__ = "wards"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ward_number: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    zone_number: Mapped[int] = mapped_column(Integer, nullable=False)

    lead_assignments: Mapped[list["LeadAssignment"]] = relationship(back_populates="ward")
