from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, DECIMAL, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import db


class SaleDetailModel(db.Model):
    __tablename__ = "sale_details"

    id: Mapped[int] = mapped_column(Integer,primary_key=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[Float] = mapped_column(DECIMAL(10, 4), nullable=False)
    total: Mapped[Float] = mapped_column(DECIMAL(10, 4), nullable=False)

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=True)
    sale_id: Mapped[int] = mapped_column(ForeignKey("sales.id"), nullable=True)

    product = relationship("ProductModel", back_populates="sale_details")
    sale = relationship("SaleModel", back_populates="sale_details")
