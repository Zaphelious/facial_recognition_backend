from src.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String, Boolean, DateTime, func, Numeric
from datetime import datetime
from pgvector.sqlalchemy import Vector
from decimal import Decimal
from src.helpers.helpers import get_ph_time

class Employee(Base):

    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    first_name: Mapped[str] = mapped_column(String(50), index=True)
    last_name: Mapped[str] = mapped_column(String(50), index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id", ondelete="CASCADE"))
    department: Mapped["Department"] = relationship(back_populates="employees")
    face_data: Mapped["Embeddings"] = relationship(back_populates="employee")
    logs: Mapped[list["Log"]] = relationship(back_populates="employee")


class Department(Base):

    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), index=True)
    employees: Mapped[list[Employee]] = relationship(back_populates="department")

class Embeddings(Base):

    __tablename__ = "facial_embeddings"

    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"),
        primary_key=True
    )

    embedding: Mapped[list[float]] = mapped_column(Vector(512))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    employee: Mapped["Employee"] = relationship(back_populates="face_data")


class Log(Base):

    __tablename__ = "logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id", ondelete="CASCADE"))
    log_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=get_ph_time())
    status: Mapped[str] = mapped_column(String(10))
    confidence: Mapped[Decimal] = mapped_column(Numeric(5,2), default=0)

    employee: Mapped["Employee"] = relationship(back_populates="logs")