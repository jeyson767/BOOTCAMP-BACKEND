import json

from flask import current_app, request
from flask_restful import Resource
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import AuthorModel, BookModel, CategoryModel
from schemas import BookSchema
from utils import (
    CloudinaryConfigurationError,
    CloudinaryService,
    CloudinaryUploadError,
)

cloudinary_service = CloudinaryService()


def _payload():
    if request.is_json:
        return request.get_json(silent=True) or {}
    return request.form.to_dict()


def _validation_response(error):
    return {"message": "Datos inválidos", "errors": json.loads(error.json())}, 400


def _image_response(error):
    if isinstance(error, CloudinaryConfigurationError):
        current_app.logger.error("%s", error)
        return {"message": "Cloudinary no está configurado."}, 503

    current_app.logger.exception("Error al comunicarse con Cloudinary.")
    return {"message": "No se pudo procesar la imagen."}, 502


def _valid_image(image):
    return image and image.filename and image.mimetype.startswith("image/")


def _related_records_exist(data):
    author = db.session.get(AuthorModel, data.author_id)
    category = db.session.get(CategoryModel, data.category_id)
    return author, category


def _cleanup_uploaded_image(public_id):
    try:
        cloudinary_service.delete_image(public_id)
    except (CloudinaryConfigurationError, CloudinaryUploadError):
        current_app.logger.exception("No se pudo limpiar una imagen de Cloudinary.")


class BookListResource(Resource):
    def get(self):
        books = BookModel.query.order_by(BookModel.id).all()
        return [book.to_dict() for book in books], 200

    def post(self):
        try:
            data = BookSchema(**_payload())
        except ValidationError as error:
            return _validation_response(error)

        image = request.files.get("image")
        if not _valid_image(image):
            return {"message": "Envía una portada válida en el campo 'image'."}, 400

        author, category = _related_records_exist(data)
        if not author or not category:
            return {"message": "El autor o la categoría no existen."}, 404

        try:
            cover_url, cover_public_id = cloudinary_service.upload_image(image)
        except (CloudinaryConfigurationError, CloudinaryUploadError) as error:
            return _image_response(error)

        book = BookModel(
            **data.model_dump(),
            cover_url=cover_url,
            cover_public_id=cover_public_id,
        )
        db.session.add(book)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            _cleanup_uploaded_image(cover_public_id)
            current_app.logger.exception("No se pudo guardar el libro.")
            return {"message": "No se pudo guardar el libro."}, 500

        return book.to_dict(), 201


class BookResource(Resource):
    def get(self, book_id):
        book = db.session.get(BookModel, book_id)
        if not book:
            return {"message": "Libro no encontrado."}, 404
        return book.to_dict(), 200

    def put(self, book_id):
        book = db.session.get(BookModel, book_id)
        if not book:
            return {"message": "Libro no encontrado."}, 404

        try:
            data = BookSchema(**_payload())
        except ValidationError as error:
            return _validation_response(error)

        image = request.files.get("image")
        if image and not _valid_image(image):
            return {"message": "La portada debe ser una imagen válida."}, 400

        author, category = _related_records_exist(data)
        if not author or not category:
            return {"message": "El autor o la categoría no existen."}, 404

        old_public_id = book.cover_public_id
        new_public_id = None
        if image:
            try:
                book.cover_url, new_public_id = cloudinary_service.upload_image(image)
                book.cover_public_id = new_public_id
            except (CloudinaryConfigurationError, CloudinaryUploadError) as error:
                return _image_response(error)

        for field, value in data.model_dump().items():
            setattr(book, field, value)

        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            if new_public_id:
                _cleanup_uploaded_image(new_public_id)
            current_app.logger.exception("No se pudo actualizar el libro.")
            return {"message": "No se pudo actualizar el libro."}, 500

        warning = None
        if new_public_id:
            try:
                cloudinary_service.delete_image(old_public_id)
            except (CloudinaryConfigurationError, CloudinaryUploadError):
                current_app.logger.exception("No se pudo eliminar la portada anterior.")
                warning = "El libro se actualizó, pero no se pudo eliminar la portada anterior."

        response = book.to_dict()
        if warning:
            response["warning"] = warning
        return response, 200

    def delete(self, book_id):
        book = db.session.get(BookModel, book_id)
        if not book:
            return {"message": "Libro no encontrado."}, 404

        public_id = book.cover_public_id
        db.session.delete(book)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            current_app.logger.exception("No se pudo eliminar el libro.")
            return {"message": "No se pudo eliminar el libro."}, 500

        response = {"message": "Libro eliminado correctamente."}
        try:
            cloudinary_service.delete_image(public_id)
        except (CloudinaryConfigurationError, CloudinaryUploadError):
            current_app.logger.exception("No se pudo eliminar la portada del libro.")
            response["warning"] = (
                "El libro se eliminó, pero no se pudo eliminar su portada en Cloudinary."
            )
        return response, 200
