from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict
from database import read_db, write_db

app = FastAPI()

class User(BaseModel):
    name: str
    pin: str

class Transaction(BaseModel):
    name: str
    pin: str
    amount: float

class Transfer(BaseModel):
    sender_name: str
    sender_pin: str
    receiver_name: str
    amount: float

@app.post("/register")
async def register(user: User):
    db = read_db()
    if user.name in db:
        raise HTTPException(status_code=400, detail="User already exists")
    db[user.name] = {"pin": user.pin, "balance": 0.0}
    write_db(db)
    return {"message": "User registered successfully"}

@app.post("/login")
async def login(user: User):
    db = read_db()
    if user.name not in db or db[user.name]["pin"] != user.pin:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    return {"message": "Login successful"}

@app.get("/balance/{name}")
async def get_balance(name: str):
    db = read_db()
    if name not in db:
        raise HTTPException(status_code=404, detail="User not found")
    return {"balance": db[name]["balance"]}

@app.post("/deposit")
async def deposit(transaction: Transaction):
    db = read_db()
    if transaction.name not in db or db[transaction.name]["pin"] != transaction.pin:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    if transaction.amount <= 0:
        raise HTTPException(status_code=400, detail="Deposit amount must be greater than 0")
    db[transaction.name]["balance"] += transaction.amount
    write_db(db)
    return {"message": "Deposit successful", "new_balance": db[transaction.name]["balance"]}

@app.post("/withdraw")
async def withdraw(transaction: Transaction):
    db = read_db()
    if transaction.name not in db or db[transaction.name]["pin"] != transaction.pin:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    if transaction.amount <= 0:
        raise HTTPException(status_code=400, detail="Withdrawal amount must be greater than 0")
    if db[transaction.name]["balance"] < transaction.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    db[transaction.name]["balance"] -= transaction.amount
    write_db(db)
    return {"message": "Withdrawal successful", "new_balance": db[transaction.name]["balance"]}

@app.get("/users")
async def get_users():
    db = read_db()
    return {"users": list(db.keys())}

@app.post("/transfer")
async def transfer(transfer: Transfer):
    db = read_db()
    if transfer.sender_name not in db or db[transfer.sender_name]["pin"] != transfer.sender_pin:
        raise HTTPException(status_code=400, detail="Invalid sender credentials")
    if transfer.receiver_name not in db:
        raise HTTPException(status_code=404, detail="Receiver not found")
    if transfer.amount <= 0:
        raise HTTPException(status_code=400, detail="Transfer amount must be greater than 0")
    if db[transfer.sender_name]["balance"] < transfer.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    db[transfer.sender_name]["balance"] -= transfer.amount
    db[transfer.receiver_name]["balance"] += transfer.amount
    write_db(db)
    
    return {"message": "Transfer successful", "sender_new_balance": db[transfer.sender_name]["balance"]}
