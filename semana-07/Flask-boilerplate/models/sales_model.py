
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, DECIMAL, String, Enum as SQLEnum, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import db
from enum import Enum
from datetime import datetime

class SalesStatus(str, Enum):
    PENDING="PENDING"
    CONFIRMED="CONFIRMED"
    CANCELED="CANCELED"

class SaleModel(db.Model):
    __tablename__ = "sales"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(7), nullable=False)
    total: Mapped[float] = mapped_column(DECIMAL(10,4), nullable=False)
    status: Mapped[str] = mapped_column(SQLEnum(SalesStatus), default=SalesStatus.PENDING)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=False)

    customer = relationship("CustomerModel", back_populates="sales")
    sale_details = relationship("SaleDetailModel", back_populates="sale")
    