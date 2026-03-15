from fastapi import FastAPI, HTTPException

app = FastAPI()

# Products
products = [
    {"id": 1, "name": "Wireless Mouse", "price": 499, "stock": True},
    {"id": 2, "name": "Notebook", "price": 99, "stock": True},
    {"id": 3, "name": "USB Hub", "price": 299, "stock": False},
    {"id": 4, "name": "Pen Set", "price": 49, "stock": True}
]

cart = []
orders = []
order_counter = 1


# 1️⃣ Add to Cart
@app.post("/cart/add")
def add_to_cart(product_id: int, quantity: int = 1):

    product = None
    for p in products:
        if p["id"] == product_id:
            product = p
            break

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    if product["stock"] == False:
        raise HTTPException(status_code=400, detail=f"{product['name']} is out of stock")

    # Update quantity if already in cart
    for item in cart:
        if item["product_id"] == product_id:
            item["quantity"] += quantity
            item["subtotal"] = item["quantity"] * item["unit_price"]
            return {"message": "Cart updated", "cart_item": item}

    subtotal = product["price"] * quantity

    cart_item = {
        "product_id": product["id"],
        "product_name": product["name"],
        "quantity": quantity,
        "unit_price": product["price"],
        "subtotal": subtotal
    }

    cart.append(cart_item)

    return {"message": "Added to cart", "cart_item": cart_item}


# 2️⃣ View Cart
@app.get("/cart")
def view_cart():

    if len(cart) == 0:
        return {"message": "Cart is empty"}

    grand_total = sum(item["subtotal"] for item in cart)

    return {
        "items": cart,
        "item_count": len(cart),
        "grand_total": grand_total
    }


# 3️⃣ Remove Item
@app.delete("/cart/{product_id}")
def remove_item(product_id: int):

    for item in cart:
        if item["product_id"] == product_id:
            cart.remove(item)
            return {"message": "Item removed"}

    raise HTTPException(status_code=404, detail="Item not found in cart")


# 4️⃣ Checkout
@app.post("/cart/checkout")
def checkout(customer_name: str, delivery_address: str):

    global order_counter

    # ⭐ BONUS: Handle empty cart
    if len(cart) == 0:
        raise HTTPException(
            status_code=400,
            detail="CART_EMPTY"
        )

    created_orders = []

    for item in cart:

        order = {
            "order_id": order_counter,
            "customer_name": customer_name,
            "product": item["product_name"],
            "quantity": item["quantity"],
            "total_price": item["subtotal"],
            "delivery_address": delivery_address
        }

        orders.append(order)
        created_orders.append(order)

        order_counter += 1

    cart.clear()

    return {
        "message": "Checkout successful",
        "orders_placed": len(created_orders),
        "orders": created_orders
    }


# 5️⃣ View Orders
@app.get("/orders")
def get_orders():

    return {
        "orders": orders,
        "total_orders": len(orders)
    }