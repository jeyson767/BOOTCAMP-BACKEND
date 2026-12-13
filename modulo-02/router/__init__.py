from flask_restful import Api

from resources import (
    AuthorResource,
    BookListResource,
    BookResource,
    CategoryResource,
)


def register_routes(api: Api):
    api.add_resource(AuthorResource, "/api/authors")
    api.add_resource(CategoryResource, "/api/categories")
    api.add_resource(BookListResource, "/api/books")
    api.add_resource(BookResource, "/api/books/<int:book_id>")
