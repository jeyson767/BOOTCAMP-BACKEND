from db import db
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String

class RoleModel(db.Model):
    __tablename__ = "roles"

    id:Mapped[int] = mapped_column(Integer, primary_key=True)
    name:Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    users = relationship("UserModel", back_populates="role")

    def to_json(self):
        return {
            "id": self.id,
            "name": self.name
        }