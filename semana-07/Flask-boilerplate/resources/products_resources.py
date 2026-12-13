from flask import request
from flask_restful import Resource
from db import db
from schemas import ProductSchema
from utils import CloudinaryHelper
from models import ProductModel

cloudinary_helper = CloudinaryHelper()


class ProductResource(Resource):
    def post(self):

        try:
            data = request.form
            validated_data = ProductSchema(**data)

            image = request.files.get("image")
            if not image:
                return {
                    "msg": "La imagen es obligatoria"
                }, 400

            # Una sola subida a Cloudinary
            secure_url, public_id = cloudinary_helper.upload_image(image)

            if not secure_url:
                return {
                    "msg": "Error al subir la imagen"
                }, 400

            # Generar código correlativo (P-01, P-02, ...)
            last_product = ProductModel.query.order_by(ProductModel.id.desc()).first()
            next_number = (last_product.id + 1) if last_product else 1
            generated_code = f"P-{next_number:02d}"

            new_product = ProductModel(
                name=validated_data.name,
                code=generated_code,
                description=validated_data.description,
                image=public_id,
                brand=validated_data.brand,
                price=validated_data.price,
                size=validated_data.size,
                stock=validated_data.stock,
                category_id=validated_data.category_id
            )

            db.session.add(new_product)
            db.session.commit()

            return {
                "msg": "Producto creado exitosamente",
                "code": generated_code
            }, 201

        except Exception as e:
            db.session.rollback()
            print(str(e))
            return {
                "msg": "Hubo un error en el servidor"
            }, 500

    def get(self):
        try:
            products = ProductModel.query.filter_by(is_active=True)
            response=[]

            for product in products:
                response.append(product.to_json())
            return response
        
        except Exception:
            return {
                "msg": "Hubo un error en el servidor"
            },500        