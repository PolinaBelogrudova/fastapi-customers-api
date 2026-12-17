import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@pytest.fixture
def auth_token():
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "secret"}
    )
    return response.json()["access_token"]


def get_headers(token):
    return {"Authorization": f"Bearer {token}"}


# 1. Успешный логин и получение токена
def test_login_success():
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "secret"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


# 2. Отказ в доступе без токена (401)
def test_access_without_token():
    response = client.get("/api/v1/customers")
    assert response.status_code == 401


# 3. Доступ к защищённому эндпоинту с валидным токеном
def test_access_with_valid_token(auth_token):
    response = client.get("/api/v1/customers", headers=get_headers(auth_token))
    assert response.status_code == 200


# 4. Создание сущности и проверка статуса 201
def test_create_customer(auth_token):
    new_customer = {
        "name": "Полина Белогрудова",
        "email": "polina@belog.ru",
        "phone": "+79001234567",
        "segment": "VIP"
    }
    response = client.post(
        "/api/v1/customers",
        json=new_customer,
        headers=get_headers(auth_token)
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Полина Белогрудова"


# 5. Получение списка сущностей
def test_list_customers(auth_token):
    response = client.get("/api/v1/customers", headers=get_headers(auth_token))
    assert response.status_code == 200
    assert isinstance(response.json(), list)


# 6. Обработка несуществующего ID (404)
def test_get_non_existent_customer(auth_token):
    response = client.get(
        "/api/v1/customers/9999",
        headers=get_headers(auth_token)
    )
    assert response.status_code == 404