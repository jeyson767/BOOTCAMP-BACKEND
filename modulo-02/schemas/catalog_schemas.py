from pydantic import BaseModel, Field


class AuthorCreateSchema(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    bio: str | None = None


class CategoryCreateSchema(BaseModel):
    name: str = Field(min_length=1, max_length=80)


class BookSchema(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    published_year: int | None = Field(default=None, ge=0, le=9999)
    author_id: int = Field(gt=0)
    category_id: int = Field(gt=0)
