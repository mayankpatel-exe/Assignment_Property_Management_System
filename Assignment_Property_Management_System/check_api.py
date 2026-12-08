"""
Run this while the server is up to check all APIs.

  python manage.py runserver
  python check_api.py
"""

import json
import urllib.error
import urllib.request
from datetime import date, timedelta

BASE = "http://127.0.0.1:8000"
passed = 0
failed = 0


def ask(method, path, data=None, token=None):
    url = BASE + path
    body = None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if data is not None:
        body = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as res:
            raw = res.read().decode("utf-8")
            return res.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            payload = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            payload = {"raw": raw}
        return e.code, payload
    except urllib.error.URLError as e:
        return None, {"error": str(e)}


def check(name, ok, detail=""):
    global passed, failed
    if ok:
        passed += 1
        print("PASS ", name, ("-> " + detail) if detail else "")
    else:
        failed += 1
        print("FAIL ", name, ("-> " + detail) if detail else "")


def main():
    print("Checking APIs at", BASE)
    print("-" * 50)

    # server up?
    status, _ = ask("GET", "/api/properties/")
    if status is None:
        print("Server is not running.")
        print("Open another terminal and run:")
        print("  python manage.py runserver")
        print("Then run this file again:")
        print("  python check_api.py")
        return

    # auth
    status, data = ask(
        "POST",
        "/api/auth/register/",
        {
            "username": "check_user",
            "email": "check_user@example.com",
            "password": "check12345",
        },
    )
    check("register", status in (201, 400), str(status))

    status, data = ask(
        "POST",
        "/api/auth/login/",
        {"username": "check_user", "password": "check12345"},
    )
    token = data.get("access")
    check("login", status == 200 and bool(token), str(status))
    if not token:
        print("Cannot continue without token.")
        return

    # properties
    status, data = ask(
        "POST",
        "/api/properties/",
        {"name": "Check Building", "address": "1 Check Street"},
        token,
    )
    prop_id = data.get("id")
    check("POST /api/properties", status == 201, json.dumps(data))

    status, data = ask("GET", "/api/properties/", token=token)
    check("GET /api/properties", status == 200, "count=" + str(len(data) if isinstance(data, list) else 0))

    status, data = ask("GET", f"/api/properties/{prop_id}/", token=token)
    check("GET /api/properties/:id", status == 200, json.dumps(data))

    # units
    status, data = ask(
        "POST",
        f"/api/properties/{prop_id}/units/",
        {"unit_number": "C1", "monthly_rent": "1000.00", "status": "available"},
        token,
    )
    unit_id = data.get("id")
    check("POST /api/properties/:id/units", status == 201, json.dumps(data))

    status, data = ask("GET", "/api/units/", token=token)
    check("GET /api/units", status == 200, "count=" + str(len(data) if isinstance(data, list) else 0))

    status, data = ask("GET", "/api/units/?status=available", token=token)
    check("GET /api/units?status=available", status == 200, json.dumps(data)[:120])

    # member needs an accounts.User id, create a fresh one each run
    stamp = date.today().isoformat().replace("-", "") + str(date.today().toordinal())
    status, user_data = ask(
        "POST",
        "/api/auth/register/",
        {
            "username": "check_tenant_" + stamp,
            "email": "check_tenant_" + stamp + "@example.com",
            "password": "check12345",
        },
    )
    user_id = user_data.get("id")
    check("register tenant user", status == 201 and bool(user_id), str(status))

    status, data = ask(
        "POST",
        "/api/members/",
        {
            "full_name": "Check Tenant",
            "email": "check_member_" + stamp + "@example.com",
            "user": user_id,
        },
        token,
    )
    member_id = data.get("id")
    check("POST /api/members", status == 201, json.dumps(data))

    status, data = ask("GET", "/api/members/", token=token)
    check("GET /api/members", status == 200, "count=" + str(len(data) if isinstance(data, list) else 0))

    # contracts
    today = date.today()
    status, data = ask(
        "POST",
        "/api/contracts/",
        {
            "memeber": member_id,
            "unit": unit_id,
            "start_date": str(today - timedelta(days=1)),
            "end_date": str(today + timedelta(days=30)),
        },
        token,
    )
    check("POST /api/contracts", status == 201, json.dumps(data))

    status, data = ask("GET", "/api/contracts/", token=token)
    check("GET /api/contracts", status == 200, "count=" + str(len(data) if isinstance(data, list) else 0))

    status, data = ask("GET", "/api/contracts/?active=true", token=token)
    check("GET /api/contracts?active=true", status == 200, "count=" + str(len(data) if isinstance(data, list) else 0))

    print("-" * 50)
    print("Passed:", passed)
    print("Failed:", failed)
    if failed == 0:
        print("Everything looks good.")
    else:
        print("Some checks failed.")


if __name__ == "__main__":
    main()
