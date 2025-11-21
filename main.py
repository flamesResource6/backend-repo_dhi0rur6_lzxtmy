import os
from datetime import datetime
from typing import List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from schemas import Product, Order, PaymentIntent
from database import db, create_document, get_documents, get_document_by_id, update_document

app = FastAPI(title="SA Clothing Store API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "SA Clothing Store Backend Running"}

@app.get("/test")
def test_database():
    response = {
        "backend": "✅ Running",
        "database": "❌ Not Available",
        "database_url": None,
        "database_name": None,
        "connection_status": "Not Connected",
        "collections": []
    }
    try:
        if db is not None:
            response["database"] = "✅ Available"
            response["database_url"] = "✅ Configured"
            response["database_name"] = db.name if hasattr(db, 'name') else "✅ Connected"
            response["connection_status"] = "Connected"
            try:
                collections = db.list_collection_names()
                response["collections"] = collections[:10]
                response["database"] = "✅ Connected & Working"
            except Exception as e:
                response["database"] = f"⚠️  Connected but Error: {str(e)[:50]}"
        else:
            response["database"] = "⚠️  Available but not initialized"
    except Exception as e:
        response["database"] = f"❌ Error: {str(e)[:50]}"

    response["database_url"] = "✅ Set" if os.getenv("DATABASE_URL") else "❌ Not Set"
    response["database_name"] = "✅ Set" if os.getenv("DATABASE_NAME") else "❌ Not Set"
    return response

# -----------------------------
# Products
# -----------------------------

@app.post("/api/products", response_model=dict)
def create_product_api(product: Product):
    try:
        prod_id = create_document("products", product.model_dump())
        return {"id": prod_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/products", response_model=List[dict])
def list_products_api(limit: int = 50):
    try:
        products = get_documents("products", {}, limit)
        return products
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/products/{product_id}")
def get_product_api(product_id: str):
    try:
        product = get_document_by_id("products", product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# -----------------------------
# Orders (simplified)
# -----------------------------

@app.post("/api/orders", response_model=dict)
def create_order_api(order: Order):
    try:
        data = order.model_dump()
        data["created_at"] = datetime.utcnow()
        order_id = create_document("orders", data)
        return {"id": order_id, "status": "pending"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# -----------------------------
# Payments (mock provider)
# -----------------------------

class PaymentResponse(BaseModel):
    client_secret: str
    provider: str
    status: str

@app.post("/api/payments/intent", response_model=PaymentResponse)
def create_payment_intent(payload: PaymentIntent):
    # In production, integrate Yoco/Paystack/PayFast for South Africa.
    # Here we return a mocked client secret to simulate checkout.
    fake_secret = f"fake_{int(payload.amount*100)}_{payload.currency.lower()}_{payload.provider}"
    return PaymentResponse(client_secret=fake_secret, provider=payload.provider, status="requires_action")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
