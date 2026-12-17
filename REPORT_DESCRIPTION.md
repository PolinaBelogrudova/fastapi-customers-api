## ОПИСАНИЕ РАБОТЫ И СКРИНШОТОВ

Практическое занятие № 7. Тема: Разработка REST API.
Вариант 1 — Клиент (Customer).
Стек: FastAPI + uvicorn + Pydantic + python-jose + pytest + httpx.
Аутентификация: JWT (HS256, срок жизни 30 минут), заголовок Authorization: Bearer <token>.

Бизнес-сущность «Клиент» — учёт контрагентов.
Поля: id, name, email, phone, segment.
Обоснование: идентификация контрагента, контактные данные, сегментация базы (Standard / VIP / Premium).

## СТРУКТУРА ПРОЕКТА

project/
- app/
  - __init__.py
  - main.py            # точка входа, CRUD-маршруты, /login
  - models.py          # Pydantic-модели Customer
  - auth.py            # JWT: создание и проверка токена (HTTPBearer)
- tests/
  - test_api.py        # 6 тестов pytest
- screenshots/         # скриншоты для отчёта
- report.md            # текст отчёта
- REPORT_DESCRIPTION.md  # этот файл
- requirements.txt
- pytest.ini
- .gitignore

## КОНТРАКТ API

POST   /api/v1/auth/login              — получение JWT по логину/паролю — без аутентификации
GET    /api/v1/customers               — список клиентов                — требует аутентификации
GET    /api/v1/customers/{customer_id} — клиент по ID                   — требует аутентификации
POST   /api/v1/customers               — создание клиента              — требует аутентификации
PUT    /api/v1/customers/{customer_id} — обновление клиента            — требует аутентификации
DELETE /api/v1/customers/{customer_id} — удаление клиента              — требует аутентификации

## ОПИСАНИЕ СКРИНШОТОВ (папка screenshots/)

- 01_Общий вид.png — общий вид Swagger UI (/docs): заголовок, версия 1.0.0, список всех 6 эндпоинтов.
- 02_login_200.png — POST /api/v1/auth/login, Code 200, в ответе access_token (JWT) и token_type: bearer.
- 03_authorize_ввод.png — окно Authorize, схема HTTPBearer (http, Bearer), статус Authorized.
- 04_authorize_вывод.png — окно Authorize, схема HTTPBearer (http, Bearer), статус Authorized.
- 05_post_201.png — POST /api/v1/customers, Code 201, создан клиент с id: 1, segment: VIP.
- 06_get_list_200.png — GET /api/v1/customers, Code 200, массив с созданным клиентом.
- 07_get_by_id_200.png — GET /api/v1/customers/1, Code 200, данные клиента.
- 08_put_200.png — PUT /api/v1/customers/1, Code 200, segment изменён на Premium.
- 09_delete_204.png — DELETE /api/v1/customers/1, Code 204, тело пустое.
- 10_get_404.png — GET /api/v1/customers/999, Code 404, {"detail": "Клиент не найден"}.
- 11_no_token_401.png — GET /api/v1/customers без заголовка Authorization, Code 401, {"detail": "Неверный токен или срок действия истек"}.
- 12_pytest_6_passed_1.png — вывод python -m pytest tests/ -v, все 6 тестов PASSED.
- 13_pytest_6_passed_2.png — вывод python -m pytest tests/ -v, все 6 тестов PASSED.

## ТЕСТИРОВАНИЕ

Команда: python -m pytest tests/ -v
Результат: 6 passed.
Покрытые сценарии:
1. Успешный логин и получение токена (200).
2. Отказ в доступе без токена (401).
3. Доступ к защищённому эндпоинту с валидным токеном (200).
4. Создание сущности (201).
5. Получение списка сущностей (200).
6. Обработка несуществующего ID (404).

## СООТВЕТСТВИЕ REST

- Клиент-серверная архитектура.
- Stateless: каждый запрос несёт JWT.
- Единообразие интерфейса: ресурсные URI + HTTP-методы.
- Кэшируемость: GET-запросы.
- Корректные статус-коды: 200, 201, 204, 401, 404, 422.

## ЗАПУСК ЛОКАЛЬНО

python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

Документация: http://127.0.0.1:8000/docs
Тесты: python -m pytest tests/ -v