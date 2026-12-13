from flask_restful import Resource
from flask import request
from pydantic import ValidationError
from db import db
from schemas import UserRegisterSchema, UserLoginSchema
from models import UserModel
import bcrypt


class RegisterResource(Resource):
    def post(self):
        try:
            data = request.get_json()
            validated_data = UserRegisterSchema(**data)

            email_normalized = validated_data.email.lower().strip()
            existing_user = UserModel.query.filter_by(email=email_normalized).first()

            if existing_user:
                return {
                    "msg": "Email ya registrado"
                }, 400

            # Encriptación de contraseñas con bcrypt
            bytes_password = validated_data.password.encode("utf-8")
            hashed_password = bcrypt.hashpw(bytes_password, bcrypt.gensalt())
            final_password = hashed_password.decode("utf-8")

            new_user = UserModel(
                name=validated_data.name,
                lastname=validated_data.last_name,
                email=email_normalized,
                password=final_password,
                role_id=2
            )

            db.session.add(new_user)
            db.session.commit()

            return {
                "msg": "Usuario creado exitosamente"
            }, 201

        except ValidationError as e:
            return {
                "msg": "Datos inválidos",
                "errors": e.errors()
            }, 400

        except Exception as e:
            db.session.rollback()
            print("ERROR AL REGISTRAR:", str(e))
            return {
                "msg": "Hubo un error en el servidor",
                "error": str(e)
            }, 500

class LoginResource(Resource):
    def post(self):
        try:
            data = request.get_json()
            validated_data = UserLoginSchema(**data)

            user = UserModel.query.filter_by(email=validated_data.email).first()

            if not user:
                return {
                    "msg": "Email o password invalido"
                }, 401

            # 02. validar lña contraseña
            bytes_password = validated_data.password.encode("utf-8")
            bytes_hashed_password = user.password.encode("utf-8")
            password_verified = bcrypt.checkpw(bytes_password, bytes_hashed_password)

            if not password_verified: 
                return {
                    "msg": "Email o password invalido"
                }, 401
            return {
                "msg": "Inicio de sesion exitoso"
            }
        
        except Exception:
            return {
                "msg": "Hubo un error en el servidor"
            },500