from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {"id": 1, "name": "키보드", "price": 35000, "stock": 10},
    {"id": 2, "name": "마우스", "price": 20000, "stock": 15},
    {"id": 3, "name": "모니터", "price": 250000, "stock": 5},
    {"id": 4, "name": "책상", "price": 150000, "stock": 3},
    {"id": 5, "name": "의자", "price": 80000, "stock": 8}
]

@app.get("/products")
def get_products(size:int = None):
    if size is None or size > len(products):
        return {
            "count": len(products),
            "products": products
        }
    if size <= 0:
        raise HTTPException(status_code=400 , detail="1이상 입력")
    if size <= len(products):
        return {
        "count": size,
        "products": products[:size]
        }

@app.get("/products/{product_id}")
def get_product_id(product_id:int):
    for product in products:
        if product["id"] == product_id:
            return product
    raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")

class Product(BaseModel):
    name: str
    price: int
    stock: int

@app.post("/products",status_code=201)
def create_product(b2b:Product):
    name = b2b.name.strip()
    if name == "":
        raise HTTPException(status_code=400, detail="상품 이름은 빈 문자열 또는 공백일 수 없습니다.")
    if b2b.price <= 0:
        raise HTTPException(status_code=400, detail="가격은 0보다 커야 합니다.")
    if b2b.stock < 0:
        raise HTTPException(status_code=400, detail="재고는 0 이상이어야 합니다.")
    for product in products:
        if product["name"] == b2b.name:
            raise HTTPException(status_code=409, detail="중복")
    new_product = {
        "id": len(products)+1,
        "name": name,
        "price": b2b.price,
        "stock": b2b.stock
    }
    products.append(new_product)

    return new_product

@app.post("/orders")
def create_order(product_id:int = Form(), quantity:int = Form(), customer:str = Form()):
    customer = customer.strip()
    if customer == "": raise HTTPException(status_code=400, detail="주문자 이름은 공백만 입력할 수 없습니다.")
    if quantity < 1: raise HTTPException(status_code=400, detail="주문 수량은 1 이상이어야 합니다.")

    target = None
    for product in products:
        if product["id"] == product_id:
            target = product
            break
    if target is None:
        raise HTTPException(status_code=404, detail="존재하는 상품만 주문할 수 있습니다.")

    if quantity > target["stock"]:
        raise HTTPException(status_code=404, detail="재고보다 많은 수량을 주문할 수 없습니다.")

    total_price = target["price"] * quantity
    target["stock"] -= quantity

    return {
        "message": "주문이 완료되었습니다.",
        "customer": customer,
        "product_id": target["id"],
        "product_name": target["name"],
        "quantity": quantity,
        "total_price": total_price,
        "remaining_stock": target["stock"]
    }

