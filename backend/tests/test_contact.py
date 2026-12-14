from sqlalchemy import select
from app.contact_models import ContactMessage
from test_course_api import session, seed_admin

KEY = "12345678-1234-4234-8234-123456789abc"
PAYLOAD = {"full_name":"Test Visitor","phone":"۰۹۱۲۳۴۵۶۷۸۹","subject":"support","message":"Test contact message","consent":True}


def test_contact_intake_and_admin_acl(session):
    client, maker = session
    headers = {"Idempotency-Key": KEY}
    for patch in ({"phone":"bad"},{"message":"short"},{"subject":"invalid"},{"email":"bad"},{"extra":True},{"consent":"true"},{"message":"test\x00 message"}):
        assert client.post("/api/v1/contact",json={**PAYLOAD,**patch},headers=headers).status_code == 422
    assert client.post("/api/v1/contact",json=PAYLOAD).status_code == 422
    assert client.post("/api/v1/contact",json={**PAYLOAD,"consent":False},headers=headers).status_code == 400
    first = client.post("/api/v1/contact",json=PAYLOAD,headers=headers)
    assert first.status_code == 201, first.text
    assert "no-store" in first.headers["cache-control"]
    assert set(first.json()) == {"id"}
    assert client.post("/api/v1/contact",json=PAYLOAD,headers=headers).json() == first.json()
    assert client.post("/api/v1/contact",json={**PAYLOAD,"message":"Changed contact message"},headers=headers).status_code == 409
    assert client.get("/api/v1/contact").status_code == 405
    assert client.get("/api/v1/admin/contact-messages").status_code == 401
    _, support, _ = seed_admin(client,maker,"contact-support@example.com",role="support")
    assert client.get("/api/v1/admin/contact-messages",headers=support).status_code == 403
    _, admin, _ = seed_admin(client,maker,"contact-admin@example.com")
    inbox = client.get("/api/v1/admin/contact-messages",headers=admin)
    assert inbox.status_code == 200 and inbox.json()["total"] == 1
    assert inbox.json()["items"][0]["id"] == first.json()["id"]
    assert "idempotency_hash" not in inbox.json()["items"][0]
    with maker() as db:
        row = db.scalar(select(ContactMessage))
        assert row.phone == "09123456789" and row.email is None


def test_contact_rate_limit(session):
    client, _ = session
    from uuid import uuid4
    for _ in range(3):
        assert client.post("/api/v1/contact",json=PAYLOAD,headers={"Idempotency-Key":str(uuid4())}).status_code == 201
    assert client.post("/api/v1/contact",json=PAYLOAD,headers={"Idempotency-Key":str(uuid4())}).status_code == 429
