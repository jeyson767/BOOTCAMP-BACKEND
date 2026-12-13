from flask import request
from flask_restful import Resource
from db import db
from pydantic import ValidationError
from schemas import SaleSchema
from models import CustomerModel, ProductModel, SaleDetailModel, SaleModel
import requests
from datetime import datetime
import os


class SaleResource(Resource):
    def post(self):
        try:
            data = request.get_json()
            validated_data = SaleSchema(**data)
        except ValidationError as e:
            return {"msg": "Error de validación", "errors": e.errors()}, 400

        # 01 - Búsqueda del cliente
        customer = CustomerModel.query.filter_by(
            document_number=validated_data.customer.document_number
        ).first()

        if not customer:
            return {
                "msg": "El cliente no existe, debes de crearlo"
            }, 404

        # 02 - Obtener los datos de los productos
        new_sales_details = []

        for sale_detail in validated_data.sale_details:
            product = ProductModel.query.get(sale_detail.product_id)

            if not product or not product.is_active:
                return {
                    "msg": "El producto no existe"
                }, 404

            if sale_detail.quantity > product.stock:
                return {
                    "msg": "Stock insuficiente"
                }, 400

            product.stock = product.stock - sale_detail.quantity

            new_sales_details.append(SaleDetailModel(
                quantity=sale_detail.quantity,
                price=sale_detail.price,
                total=sale_detail.total,
                product_id=sale_detail.product_id
            ))

        # 03 - Fase de venta (boletas)
        ULTIMO_CORRELATIVO_NUBEFACT = 1  # Aquí viene el último correlativo

        last_sale = SaleModel.query.order_by(SaleModel.id.desc()).first()

        if last_sale:
            last_number = last_sale.id + 1
        else:
            last_number = ULTIMO_CORRELATIVO_NUBEFACT

        new_sale = SaleModel(
            code=f"B-{last_number}",
            total=validated_data.total,
            customer_id=customer.id
        )

        db.session.add(new_sale)
        db.session.flush()

        for detail in new_sales_details:
            detail.sale_id = new_sale.id
            db.session.add(detail)

        # 04 - Fase de conversión a NubeFact
        items = []
        total_gravada = 0  # Total sin IGV
        total_igv = 0      # Total del IGV
        total_general = 0

        for sale_detail in validated_data.sale_details:
            product = ProductModel.query.get(sale_detail.product_id)

            precio_unitario = sale_detail.price
            cantidad = sale_detail.quantity
            valor_unitario = round(precio_unitario / 1.18, 2)
            total = round(precio_unitario * cantidad, 2)
            subtotal = round(valor_unitario * cantidad, 2)
            IGV = round(total - subtotal, 2)

            items.append({
                "unidad_de_medida": "NIU",
                "descripcion": product.name,
                "cantidad": cantidad,
                "valor_unitario": valor_unitario,
                "precio_unitario": precio_unitario,
                "subtotal": subtotal,
                "tipo_de_igv": 1,
                "igv": IGV,
                "total": total
            })

            total_gravada += subtotal
            total_igv += IGV
            total_general += total

        # Armar el payload que se enviará a NubeFact
        payload = {
            "operacion": "generar_comprobante",
            "tipo_de_comprobante": 2,  # 2 boletas - 1 facturas
            "serie": "BBB1",  # Serie Boletas BBB1 - Facturas FFF1
            "numero": last_number,  # Correlativo
            "sunat_transaction": 1,
            "cliente_tipo_de_documento": "1",  # 6 RUC - 1 DNI
            "cliente_numero_de_documento": customer.document_number,
            "cliente_denominacion": f"{customer.last_name} {customer.name}",
            "cliente_direccion": customer.address,
            "fecha_de_emision": datetime.now().strftime("%d-%m-%Y"),
            "moneda": 1,  # 1 PEN, 2 USD
            "porcentaje_de_igv": 18,
            "total_gravada": round(total_gravada, 2),
            "total_igv": round(total_igv, 2),
            "total": round(total_general, 2),
            "items": items
        }

        # Vamos a comunicarnos con NUBEFACT
        response = requests.post(
            url=os.getenv("NUBEFACT_URL"),
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + os.getenv("NUBEFACT_TOKEN")
            },
            json=payload
        )

        if response.status_code != 200:
            db.session.rollback()
            return {
                "msg": "No se pudo enviar la factura a NubeFact",
                "detalle": response.json()
            }, 400

        # Si todo sale OK
        new_sale.status = "CONFIRMED"
        db.session.commit()

        return {
            "msg": "Producto vendido exitosamente"
        }, 201