from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import db


class CategoryModel(db.Model):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    #relacion
    products= relationship("ProductModel", back_populates="categories")

    def to_json(self):
        return {
            "id": self.id,
            "name": self.name,
            "is_active": self.is_active
        }

    