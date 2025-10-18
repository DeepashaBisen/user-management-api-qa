from flask import Flask, request, jsonify
from uuid import uuid4
from pydantic import BaseModel, EmailStr, ValidationError, constr
from typing import Optional
from threading import Lock

app = Flask(__name__)
store = {}
store_lock = Lock()

class CreateUserModel(BaseModel):
    username: constr(min_length=1, max_length=100)
    email: EmailStr
    full_name: Optional[str] = None

class UpdateEmailModel(BaseModel):
    email: EmailStr

def error(code: int, message: str, details: Optional[dict] = None):
    payload = {"error": {"code": code, "message": message}}
    if details:
        payload["error"]["details"] = details
    return jsonify(payload), 400

@app.route("/users", methods=["POST"])
def create_user():
    try:
        payload = request.json or {}
        data = CreateUserModel(**payload)
    except ValidationError as e:
        return error(1001, "Invalid parameters", e.model_dump())
    user_id = str(uuid4())
    user = {
        "id": user_id,
        "username": data.username,
        "email": data.email,
        "full_name": data.full_name,
        "deleted": False
    }
    with store_lock:
        for u in store.values():
            if not u["deleted"] and (u["username"] == user["username"] or u["email"] == user["email"]):
                return error(1002, "User with same username or email already exists")
        store[user_id] = user
    return jsonify({"data": user}), 201

@app.route("/users/<user_id>", methods=["GET"])
def get_user(user_id):
    with store_lock:
        u = store.get(user_id)
        if not u or u.get("deleted"):
            return error(1003, "User not found")
        return jsonify({"data": u}), 200

@app.route("/users/<user_id>/email", methods=["PUT"])
def update_email(user_id):
    try:
        payload = request.json or {}
        data = UpdateEmailModel(**payload)
    except ValidationError as e:
        return error(1004, "Invalid email", e.model_dump())
    with store_lock:
        u = store.get(user_id)
        if not u or u.get("deleted"):
            return error(1005, "User not found or deleted")
        for other_id, other in store.items():
            if other_id != user_id and not other.get("deleted") and other.get("email") == data.email:
                return error(1006, "Email already in use")
        u["email"] = data.email
        store[user_id] = u
    return jsonify({"data": u}), 200

@app.route("/users/<user_id>", methods=["DELETE"])
def delete_user(user_id):
    with store_lock:
        u = store.get(user_id)
        if not u:
            return error(1007, "User not found")
        if u.get("deleted"):
            return error(1008, "User already deleted")
        u["deleted"] = True
        store[user_id] = u
    return jsonify({"data": {"id": user_id, "deleted": True}}), 200

@app.route("/users", methods=["GET"])
def list_users():
    try:
        page = int(request.args.get("page", 1))
        size = int(request.args.get("size", 10))
        search = request.args.get("search", "").strip().lower()
    except ValueError:
        return error(1010, "Invalid pagination parameters")
    if page < 1 or size < 1 or size > 100:
        return error(1011, "Pagination out of bounds")
    with store_lock:
        users = [u for u in store.values() if not u.get("deleted")]
        if search:
            users = [u for u in users if search in u.get("username", "").lower() or search in (u.get("full_name") or "").lower() or search in u.get("email","").lower()]
        total = len(users)
        start = (page - 1) * size
        end = start + size
        page_users = users[start:end]
    return jsonify({
        "data": page_users,
        "meta": {"page": page, "size": size, "total": total}
    }), 200

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
