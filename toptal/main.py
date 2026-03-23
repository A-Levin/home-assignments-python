from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, timedelta
import uuid, hashlib, secrets, threading

app = FastAPI(title="Book Shop API")
security = HTTPBearer(auto_error=False)

# --- In-memory storage ---
users: dict[str, dict] = {}
sessions: dict[str, str] = {}  # token -> user_id
categories: dict[str, dict] = {}
books: dict[str, dict] = {}
carts: dict[str, dict] = {}  # user_id -> {book_id: reserved_at}
cart_lock = threading.Lock()

# --- Auth helpers ---
def hash_password(pwd: str) -> str:
    return hashlib.sha256(pwd.encode()).hexdigest()

def get_current_user(creds: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    if not creds:
        return None
    return sessions.get(creds.credentials)

def require_user(user_id=Depends(get_current_user)):
    if not user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user_id

def require_admin(user_id=Depends(get_current_user)):
    if not user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    if not users[user_id].get("is_admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    return user_id

# --- Schemas ---
class RegisterRequest(BaseModel):
    email: str
    password: str

class BookCreate(BaseModel):
    title: str
    author: str
    year: int
    price: float
    category_id: str
    stock: int

class CategoryCreate(BaseModel):
    name: str

# --- Auth ---
@app.post("/auth/register", status_code=201)
def register(req: RegisterRequest):
    if any(u["email"] == req.email for u in users.values()):
        raise HTTPException(400, "Email already registered")
    uid = str(uuid.uuid4())
    users[uid] = {"id": uid, "email": req.email, "password": hash_password(req.password), "is_admin": False}
    return {"id": uid, "email": req.email}

@app.post("/auth/login")
def login(req: RegisterRequest):
    user = next((u for u in users.values() if u["email"] == req.email), None)
    if not user or user["password"] != hash_password(req.password):
        raise HTTPException(401, "Invalid credentials")
    token = secrets.token_hex(32)
    sessions[token] = user["id"]
    return {"token": token}

# --- Categories (admin only CRUD) ---
@app.post("/categories", status_code=201)
def create_category(data: CategoryCreate, admin=Depends(require_admin)):
    cid = str(uuid.uuid4())
    categories[cid] = {"id": cid, "name": data.name}
    return categories[cid]

@app.get("/categories")
def list_categories():
    return list(categories.values())

@app.delete("/categories/{cid}", status_code=204)
def delete_category(cid: str, admin=Depends(require_admin)):
    categories.pop(cid, None)

# --- Books ---
@app.post("/books", status_code=201)
def create_book(data: BookCreate, admin=Depends(require_admin)):
    if data.category_id not in categories:
        raise HTTPException(404, "Category not found")
    bid = str(uuid.uuid4())
    books[bid] = {**data.model_dump(), "id": bid, "created_at": datetime.utcnow().isoformat()}
    return books[bid]

@app.get("/books")
def list_books(category_id: Optional[str] = None):
    result = [b for b in books.values() if b["stock"] > 0]
    if category_id:
        result = [b for b in result if b["category_id"] == category_id]
    return result

@app.get("/books/{bid}")
def get_book(bid: str):
    book = books.get(bid)
    if not book or book["stock"] <= 0:
        raise HTTPException(404, "Book not found or out of stock")
    return book

# --- Cart ---
@app.post("/cart/{book_id}", status_code=201)
def add_to_cart(book_id: str, user_id=Depends(require_user)):
    book = books.get(book_id)
    if not book:
        raise HTTPException(404, "Book not found")

    with cart_lock:
        _release_expired_reservations()
        if book["stock"] <= 0:
            raise HTTPException(400, "Out of stock")
        cart = carts.setdefault(user_id, {})
        if book_id in cart:
            raise HTTPException(400, "Already in cart")
        cart[book_id] = datetime.utcnow()
        book["stock"] -= 1

    return {"message": "Added to cart"}

@app.get("/cart")
def view_cart(user_id=Depends(require_user)):
    _release_expired_reservations()
    cart = carts.get(user_id, {})
    return [books[bid] for bid in cart if bid in books]

@app.post("/cart/checkout")
def checkout(user_id=Depends(require_user)):
    with cart_lock:
        _release_expired_reservations()
        cart = carts.pop(user_id, {})
        if not cart:
            raise HTTPException(400, "Cart is empty")
    return {"message": "Purchase successful", "books_bought": len(cart)}

def _release_expired_reservations():
    cutoff = datetime.utcnow() - timedelta(minutes=30)
    for uid, cart in list(carts.items()):
        for book_id, reserved_at in list(cart.items()):
            if reserved_at < cutoff:
                del cart[book_id]
                if book_id in books:
                    books[book_id]["stock"] += 1

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
