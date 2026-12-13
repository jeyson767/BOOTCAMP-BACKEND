from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import db


class AuthorModel(db.Model):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)

    books = relationship("BookModel", back_populates="author")

    def to_dict(self):
        return {"id": self.id, "name": self.name, "bio": self.bio}
