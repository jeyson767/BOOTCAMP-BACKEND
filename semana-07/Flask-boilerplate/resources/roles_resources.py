from flask import request
from flask_restful import Resource
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from db import db
from models import RoleModel
from schemas import RoleSchema

class RoleResource(Resource):
    def post(self):
        try:
            data = request.get_json()
            validated_data = RoleSchema(name=data["name"])
            
            new_role = RoleModel(name=validated_data.name)
            db.session.add(new_role)
            db.session.commit()
            
            return {"msg": "Rol creado exitosamente"}, 201

        except ValidationError as e:
            return {"error": e.errors()}, 400
        except IntegrityError:
            db.session.rollback()
            return {"msg": "Ya existe un rol con ese nombre"}, 400
        except KeyError:
            return {"msg": "El campo 'name' es obligatorio"}, 400
        except Exception as e:
            db.session.rollback()
            print("ERROR REAL:", e)
            return {"msg": "Hubo un error en el servidor"}, 500

    def get(self):
        try:
            roles = RoleModel.query.all()
            result = []
            for role in roles:
                result.append(role.to_json())
            return {
                "msg": "Respuesta exitosa",
                "data": result
            }, 200
        except Exception as e:
            print("ERROR REAL:", e)
            return {
                "msg": "Hubo un error en el servidor"
            }, 500