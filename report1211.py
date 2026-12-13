from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {"id": 1, "name": "키보드", "price": 35000, "stock": 10},
    {"id": 2, "name": "마우스", "price": 20000, "stock": 15},
    {"id": 3, "name": "모니터", "price": 250000, "stock": 5},
    {"id": 4, "name": "책상", "price": 150000, "stock": 3},
    {"id": 5, "name": "의자", "price": 80000, "stock": 8},
]

# 1. 상품목록 조회
@app.get("/products")
def get_products(size:int | None = None):
    if size is not None and size<= 0:
        raise HTTPException(status_code = 400)

    result= products if size is None else products[:size]
    return {
        "count": len(result),
        "products": result,
    }

# 2. 상품 상세 조회
@app.get("/products/{product_id}")
def get_product_detail(product_id:int):
    for product in products:
        if product["id"] == product_id:
            return product
    raise HTTPException(status_code = 404, detail="상품을 찾을 수 없습니다")

# 3. 상품 등록
class ProductRegister(BaseModel):
    name: str
    price: int
    stock: int

@app.post("/products", status_code=201)
def register_product(product: ProductRegister):
    exact_name = product.name.strip()

    if not exact_name:
        raise HTTPException(status_code=400)
    if product.price <= 0:
        raise HTTPException(status_code=400)
    if product.stock < 0:
        raise HTTPException(status_code=400)

    for existing in products:
        if existing["name"] == exact_name:
            raise HTTPException(status_code=400)

    new_id = {
        "id":len(products)+1,
        "name":exact_name,
        "price":product.price,
        "stock":product.stock,
    }
    products.append(new_id)
    return new_id

# 4. 상품 주문

@app.post("/orders")
def create_order(
        product_id:int = Form(...),
        quantity:int = Form(...),
        customer:str = Form(...),
):
    customer_info = customer.strip()
    if not customer_info:
        raise HTTPException(status_code=400)
    if quantity < 1:
        raise HTTPException(status_code=400)

    target_product = None
    for product in products:
        if product["id"] == product_id:
            target_product = product
            break

    if target_product is None:
        raise HTTPException(status_code=400, detail= "상품을 찾을 수 없습니다")
    if quantity > target_product["stock"]:
        raise HTTPException(status_code=400, detail= "재고가 부족합니다")

    target_product["stock"] -= quantity
    total_price = target_product["price"] * quantity

    return{
        "message": "주문이 완료되었습니다",
        "customer": customer_info,
        "product": target_product,
        "product_id": target_product["id"],
        "product_name": target_product["name"],
        "quantity": quantity,
        "total_price": total_price,
        "remaining_stock": target_product["stock"],
    }












