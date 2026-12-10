import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .db import save_order

INVENTORY_URL = os.environ["INVENTORY_URL"]

app = FastAPI()
client = httpx.Client(base_url=INVENTORY_URL, timeout=10.0)


class OrderLine(BaseModel):
    sku: str
    quantity: int


class Order(BaseModel):
    customer_id: str
    lines: list[OrderLine]


@app.post("/orders", status_code=201)
def create_order(order: Order):
    for line in order.lines:
        resp = client.post("/reservations", json={"sku": line.sku, "quantity": line.quantity})
        if resp.status_code == 409:
            raise HTTPException(status_code=409, detail=f"{line.sku} out of stock")
        resp.raise_for_status()
    order_id = save_order(order)
    return {"order_id": order_id}
