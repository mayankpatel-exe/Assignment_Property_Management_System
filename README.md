# Property Management System

Django REST API for managing properties, units, members (tenants), and rental contracts. Auth uses JWT (`djangorestframework-simplejwt`).

## Setup

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
cd Assignment_Property_Management_System
python manage.py migrate
python manage.py runserver
```

API base URL: `http://127.0.0.1:8000`

Optional smoke test (server must be running):

```bash
python check_api.py
```

## Auth

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register/` | No | Create staff user (`username`, `email`, `password`) |
| POST | `/api/auth/login/` | No | Get JWT (`username` or email + `password`) |

Login response:

```json
{
  "refresh": "<refresh_token>",
  "access": "<access_token>"
}
```

Send the access token on protected routes:

```
Authorization: Bearer <access_token>
```

## Endpoints

### Properties

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/properties/` | List properties |
| POST | `/api/properties/` | Create property (`name`, `address`) |
| GET | `/api/properties/<id>/` | Get one property |

### Units

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/properties/<id>/units/` | Create unit under a property (`unit_number`, `monthly_rent`, `status`) |
| GET | `/api/units/` | List all units |
| GET | `/api/units/?status=available` | Filter available units |
| GET | `/api/units/?status=occupied` | Filter occupied units |

Unit `status`: `available` | `occupied`

### Members

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/members/` | List members |
| POST | `/api/members/` | Create member (`full_name`, `email`, `user`) |

`user` must be an `accounts.User` id (register a user first).

### Contracts

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/contracts/` | List contracts |
| GET | `/api/contracts/?active=true` | List currently active contracts |
| POST | `/api/contracts/` | Create contract (`memeber`, `unit`, `start_date`, `end_date`, optional `monthly_rent`) |

Notes:

- Field name for the member FK is `memeber` (existing API spelling).
- If `monthly_rent` is omitted, it defaults from the unit.
- Creating a contract marks the unit as `occupied`.
- Response includes `duration_months` and `total_contract_value` (`monthly_rent × duration_months`).

## Project layout

```
Assignment_Property_Management_System/
  accounts/     # register / login / User
  property/     # Property, Unit
  tenacny/      # Members, Contract
  manage.py
requirements.txt
```

## Example flow

```bash
# 1. Register
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"martha\",\"email\":\"martha@example.com\",\"password\":\"martha12345\"}"

# 2. Login
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"martha\",\"password\":\"martha12345\"}"

# 3. List properties (use access token from login)
curl http://127.0.0.1:8000/api/properties/ \
  -H "Authorization: Bearer <access_token>"

# 4. Occupied units
curl "http://127.0.0.1:8000/api/units/?status=occupied" \
  -H "Authorization: Bearer <access_token>"
```
