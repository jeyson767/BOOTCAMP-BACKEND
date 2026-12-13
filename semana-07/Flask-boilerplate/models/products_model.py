from decimal import Decimal

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import db


class ProductModel(db.Model):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    code: Mapped[str] = mapped_column(String(7), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    image: Mapped[str] = mapped_column(Text, nullable=False)
    brand: Mapped[str] = mapped_column(String, nullable=False)
    size: Mapped[str] = mapped_column(String(20), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 4), nullable=False)
    stock: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False)

    categories = relationship("CategoryModel", back_populates="products")
    sale_details = relationship("SaleDetailModel", back_populates="product")

    def to_json(self):
        return{
            "id":self.id,
            "name":self.name,
            "code":self.code,
            "description":self.description,
            "image":self.image,
            "brand":self.brand,
            "size":self.size,
            "price":float(self.price),
            "stock":self.stock,
            "is_active":self.is_active,
            "category":{
                "id": self.categories.id,
                "name": self.categories.name,
                "is_active": self.categories.is_active
            }
        }