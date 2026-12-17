# Отчёт по практическому занятию № 7

## Разработка REST API

**Дисциплина:** «Проектирование и разработка бизнес-ориентированного программного обеспечения»  
**Направление подготовки:** 38.03.05 «Бизнес-информатика», профиль «Бизнес-аналитика»  
**Тема:** Разработка REST API  
**Выполнила:** Белогрудова Полина, группа Б1123_38.03.05ба(1)  
**Дата:** 17.12.2026

**Вариант 1.А**

---

## 1. Выбранная бизнес-сущность и обоснование полей

**Вариант 1 — Клиент (Customer).** Бизнес-контекст: учёт контрагентов.

| Поле | Тип | Обоснование |
| :--- | :--- | :--- |
| `id` | `int` | Уникальный идентификатор клиента, генерируется сервером |
| `name` | `str` | Имя / наименование контрагента для идентификации |
| `email` | `EmailStr` | Контакт для коммуникации и рассылок; валидируется Pydantic |
| `phone` | `str` | Телефон для связи |
| `segment` | `str` | Сегмент клиента (`Standard`, `VIP`, `Premium`) — основа для маркетинговой аналитики |

Выбор полей обусловлен потребностями бизнес-аналитики: сегментация клиентской базы, контактные данные для коммуникации, уникальный идентификатор для CRUD-операций.

**Технологический стек (Вариант А):** FastAPI + uvicorn + Pydantic + python-jose + pytest + httpx.

---

## 2. Контракт API (таблица эндпоинтов)

| Метод | Путь | Назначение | Требует аутентификации |
| :--- | :--- | :--- | :--- |
| POST | `/api/v1/auth/login` | Получение JWT по логину/паролю | Нет |
| GET | `/api/v1/customers` | Список клиентов | Да |
| GET | `/api/v1/customers/{customer_id}` | Клиент по идентификатору | Да |
| POST | `/api/v1/customers` | Создание клиента | Да |
| PUT | `/api/v1/customers/{customer_id}` | Полное обновление данных | Да |
| DELETE | `/api/v1/customers/{customer_id}` | Удаление клиента | Да |

---

## 3. Фрагменты кода

### 3.1. Pydantic-модели (`app/models.py`)

```python
from pydantic import BaseModel, EmailStr, Field


class CustomerBase(BaseModel):
    name: str = Field(..., min_length=1, description="Имя клиента")
    email: EmailStr = Field(..., description="Электронная почта")
    phone: str = Field(..., description="Телефон")
    segment: str = Field(
        default="Standard",
        description="Сегмент: Standard, VIP, Premium"
    )


class CustomerCreate(CustomerBase):
    pass


class Customer(CustomerBase):
    id: int = Field(..., description="Уникальный идентификатор")

```
---

### 2 JWT-логика (`app/auth.py`)

```python
from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

SECRET_KEY = "super_secret_key_for_education_only"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

bearer_scheme = HTTPBearer(auto_error=False)


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Неверный токен или срок действия истек",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise credentials_exception

    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    return username
```

---

### 3 Маршруты и CRUD (`app/main.py`, фрагмент)

```python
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

```
---

### Блок 4 — маршруты (часть 2: GET by id, PUT, DELETE)

```python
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

```


---

### Блок 5 — Swagger + тесты

---

## 5.1 Документация Swagger UI

FastAPI автоматически генерирует OpenAPI-спецификацию на основе аннотаций типов и Pydantic-моделей. Документация доступна по `/docs` (Swagger UI) и `/redoc`.

Скриншоты лежат в папке `screenshots/` (см. `REPORT_DESCRIPTION.md` для подробного описания каждого):

- `screenshots/01_swagger_all_endpoints.png` — общий вид `/docs`
- `screenshots/02_login_200.png` — POST `/api/v1/auth/login`, Code 200
- `screenshots/03_authorize.png` — окно Authorize, HTTPBearer
- `screenshots/04_post_201.png` — POST `/api/v1/customers`, Code 201
- `screenshots/05_get_list_200.png` — GET `/api/v1/customers`, Code 200
- `screenshots/06_get_by_id_200.png` — GET `/api/v1/customers/1`, Code 200
- `screenshots/07_put_200.png` — PUT `/api/v1/customers/1`, Code 200
- `screenshots/08_delete_204.png` — DELETE `/api/v1/customers/1`, Code 204
- `screenshots/09_get_404.png` — GET `/api/v1/customers/999`, Code 404
- `screenshots/10_no_token_401.png` — GET без токена, Code 401
- `screenshots/11_pytest_6_passed.png` — вывод pytest, 6 passed

---

## 5.2 Результаты тестирования

Команда запуска:

```bash
python -m pytest tests/ -v
```

tests/test_api.py::test_login_success PASSED
tests/test_api.py::test_access_without_token PASSED
tests/test_api.py::test_access_with_valid_token PASSED
tests/test_api.py::test_create_customer PASSED
tests/test_api.py::test_list_customers PASSED
tests/test_api.py::test_get_non_existent_customer PASSED

6 passed, 7 warnings in 0.43s


---

## 6. Вывод

В ходе работы разработан RESTful API для учёта клиентов (контрагентов) на стеке FastAPI + uvicorn + Pydantic + python-jose.

- Реализованы все 5 CRUD-операций над сущностью «Клиент» с in-memory хранилищем.
- Реализована JWT-аутентификация: эндпоинт `/api/v1/auth/login` выдаёт токен со сроком жизни 30 минут; все CRUD-эндпоинты защищены зависимостью `get_current_user`, проверяющей заголовок `Authorization: Bearer <token>`; при отсутствии или невалидности токена возвращается 401.
- Документация OpenAPI/Swagger UI генерируется автоматически, дополнена метаданными приложения и описаниями эндпоинтов; кнопка Authorize корректно передаёт JWT.
- Написаны 6 тестов pytest (фикстура `auth_token`, `TestClient`), покрывающие основные сценарии; все тесты проходят.

Реализованный API соответствует принципам REST: клиент-серверная архитектура, stateless (каждый запрос содержит токен), единообразие интерфейса (ресурсные URI + HTTP-методы), кэшируемость (GET), корректные статус-коды (200/201/204/401/404/422). Цель практического занятия достигнута.
