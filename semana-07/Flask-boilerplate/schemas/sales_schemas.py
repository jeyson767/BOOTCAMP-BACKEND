from pydantic import AliasChoices, BaseModel, Field, EmailStr

class CustomerSaleSchema(BaseModel):
    name:str
    last_name:str
    email:EmailStr
    document_number:str
    address:str

class SaleDetailSchema(BaseModel):
    product_id:int
    quantity:int = Field(gt=0)
    price: float = Field(gt=0)
    total: float = Field(gt=0, validation_alias=AliasChoices("total", "subtotal"))

class SaleSchema(BaseModel):
    total: float = Field(gt=0)
    customer: CustomerSaleSchema
    sale_details: list[SaleDetailSchema]