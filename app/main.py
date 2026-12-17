from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List
from app import models, auth

app = FastAPI(
    title="Business API - Customers",
    description="REST API для учёта контрагентов (вариант 1: Клиент)",
    version="1.0.0"
)

customers_db: List[models.Customer] = []
current_id = 1


class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/api/v1/auth/login", summary="Получение JWT токена",
          description="Принимает username/password, возвращает access_token (JWT, срок жизни 30 мин).")
def login(request: LoginRequest):
    if request.username == "admin" and request.password == "secret":
        token = auth.create_access_token(data={"sub": request.username})
        return {"access_token": token, "token_type": "bearer"}
    raise HTTPException(status_code=401, detail="Неверный логин или пароль")


@app.get("/api/v1/customers", response_model=List[models.Customer],
         summary="Список клиентов")
def list_customers(current_user: str = Depends(auth.get_current_user)):
    return customers_db


@app.post("/api/v1/customers", response_model=models.Customer, status_code=201,
          summary="Создать клиента")
def create_customer(customer: models.CustomerCreate,
                    current_user: str = Depends(auth.get_current_user)):
    global current_id
    new_customer = models.Customer(id=current_id, **customer.dict())
    customers_db.append(new_customer)
    current_id += 1
    return new_customer


@app.get("/api/v1/customers/{customer_id}", response_model=models.Customer,
         summary="Клиент по ID")
def get_customer(customer_id: int,
                 current_user: str = Depends(auth.get_current_user)):
    for cust in customers_db:
        if cust.id == customer_id:
            return cust
    raise HTTPException(status_code=404, detail="Клиент не найден")


@app.put("/api/v1/customers/{customer_id}", response_model=models.Customer,
         summary="Обновить клиента")
def update_customer(customer_id: int, customer: models.CustomerCreate,
                    current_user: str = Depends(auth.get_current_user)):
    for i, cust in enumerate(customers_db):
        if cust.id == customer_id:
            updated_customer = models.Customer(id=customer_id, **customer.dict())
            customers_db[i] = updated_customer
            return updated_customer
    raise HTTPException(status_code=404, detail="Клиент не найден")


@app.delete("/api/v1/customers/{customer_id}", status_code=204,
            summary="Удалить клиента")
def delete_customer(customer_id: int,
                    current_user: str = Depends(auth.get_current_user)):
    for i, cust in enumerate(customers_db):
        if cust.id == customer_id:
            customers_db.pop(i)
            return
    raise HTTPException(status_code=404, detail="Клиент не найден")


@app.get("/", summary="Корневой эндпоинт")
def root():
    return {
        "message": "Business API - Customers",
        "docs": "/docs",
        "redoc": "/redoc",
        "version": "1.0.0"
    }