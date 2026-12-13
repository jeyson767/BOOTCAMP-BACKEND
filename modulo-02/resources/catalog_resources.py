import json

from flask import current_app, request
from flask_restful import Resource
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from db import db
from models import AuthorModel, CategoryModel
from schemas import AuthorCreateSchema, CategoryCreateSchema


def _validation_response(error):
    return {"message": "Datos inválidos", "errors": json.loads(error.json())}, 400


class AuthorResource(Resource):
    def get(self):
        authors = AuthorModel.query.order_by(AuthorModel.name).all()
        return [author.to_dict() for author in authors], 200

    def post(self):
        try:
            data = AuthorCreateSchema(**(request.get_json(silent=True) or {}))
        except ValidationError as error:
            return _validation_response(error)

        author = AuthorModel(name=data.name, bio=data.bio)
        db.session.add(author)
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            current_app.logger.exception("No se pudo guardar el autor.")
            return {"message": "No se pudo guardar el autor."}, 500

        return author.to_dict(), 201


class CategoryResource(Resource):
    def get(self):
        categories = CategoryModel.query.order_by(CategoryModel.name).all()
        return [category.to_dict() for category in categories], 200

    def post(self):
        try:
            data = CategoryCreateSchema(**(request.get_json(silent=True) or {}))
        except ValidationError as error:
            return _validation_response(error)

        category = CategoryModel(name=data.name)
        db.session.add(category)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"message": "Ya existe una categoría con ese nombre."}, 409
        except SQLAlchemyError:
            db.session.rollback()
            current_app.logger.exception("No se pudo guardar la categoría.")
            return {"message": "No se pudo guardar la categoría."}, 500

        return category.to_dict(), 201
