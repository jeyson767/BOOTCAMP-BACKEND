import os

from dotenv import load_dotenv
from flask import Flask
from flask_migrate import Migrate
from flask_restful import Api

from db import db

load_dotenv()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SECRET_KEY=os.getenv("SECRET_KEY"),
        DEBUG=os.getenv("DEBUG", "false").lower() == "true",
        CLOUDINARY_CLOUD_NAME=os.getenv("CLOUDINARY_CLOUD_NAME"),
        CLOUDINARY_API_KEY=os.getenv("CLOUDINARY_API_KEY"),
        CLOUDINARY_API_SECRET=os.getenv("CLOUDINARY_API_SECRET"),
    )
    if test_config:
        app.config.update(test_config)

    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError("Configura DATABASE_URL con la URL de tu base de Neon.")

    db.init_app(app)
    Migrate(app, db)
    api = Api(app)

    import models  # noqa: F401
    from router import register_routes

    register_routes(api)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])
