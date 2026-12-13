from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Boolean, ForeignKey, Integer, String, Text, DateTime, func
from db import db
from datetime import datetime


# ☢️ IMPORTANTE
# Este es un ejemplo de como puedes crear un modelo, se aconseja eliminar este modelo
class UserModel(db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    lastname: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    update_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now)
    #llave foranea
    role_id: Mapped[int] = mapped_column(ForeignKey('roles.id'), nullable=False)

    #estableceremos las relaciones de las tablas para poder acceder a los datos de una forma mas sencilla
    #users N:1 roles
    role = relationship("RoleModel", back_populates="users")