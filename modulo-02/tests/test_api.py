import os
import unittest
from io import BytesIO
from unittest.mock import patch

os.environ.setdefault("DATABASE_URL", "sqlite://")

from app import create_app
from db import db


class LibraryApiTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(
            {
                "TESTING": True,
                "SQLALCHEMY_DATABASE_URI": "sqlite://",
                "CLOUDINARY_CLOUD_NAME": "test-cloud",
                "CLOUDINARY_API_KEY": "test-key",
                "CLOUDINARY_API_SECRET": "test-secret",
            }
        )
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()
        self.client = self.app.test_client()
        self.author_id = self.client.post(
            "/api/authors", json={"name": "Ursula Le Guin"}
        ).json["id"]
        self.category_id = self.client.post(
            "/api/categories", json={"name": "Ficción"}
        ).json["id"]

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    @patch("utils.cloudinary_service.cloudinary.uploader.upload")
    def test_book_crud_and_cover_upload(self, upload_image):
        upload_image.return_value = {
            "secure_url": "https://images.example.test/book.png",
            "public_id": "modulo-02/books/book-cover",
        }
        response = self.client.post(
            "/api/books",
            data={
                "title": "The Dispossessed",
                "description": "A science fiction novel.",
                "published_year": "1974",
                "author_id": str(self.author_id),
                "category_id": str(self.category_id),
                "image": (BytesIO(b"image-bytes"), "cover.png", "image/png"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 201)
        book_id = response.json["id"]
        self.assertEqual(
            response.json["cover_url"], "https://images.example.test/book.png"
        )
        upload_image.assert_called_once()

        self.assertEqual(self.client.get("/api/books").status_code, 200)
        self.assertEqual(self.client.get(f"/api/books/{book_id}").status_code, 200)

        update = self.client.put(
            f"/api/books/{book_id}",
            json={
                "title": "The Dispossessed (Updated)",
                "description": "Updated description.",
                "published_year": 1974,
                "author_id": self.author_id,
                "category_id": self.category_id,
            },
        )
        self.assertEqual(update.status_code, 200)
        self.assertEqual(update.json["title"], "The Dispossessed (Updated)")

        with patch("utils.cloudinary_service.cloudinary.uploader.destroy"):
            deleted = self.client.delete(f"/api/books/{book_id}")
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(self.client.get(f"/api/books/{book_id}").status_code, 404)

    def test_book_requires_cover_and_valid_related_records(self):
        response = self.client.post(
            "/api/books",
            data={
                "title": "No Cover",
                "author_id": str(self.author_id),
                "category_id": str(self.category_id),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
