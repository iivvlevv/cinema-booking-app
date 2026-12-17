from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_and_get_ticket():
    resp = client.post("/tickets", json={
        "movie_title": "Интерстеллар",
        "seat_number": "A5",
        "customer_name": "Иван"

    })

    def test_bookings_page():
        resp = client.get("/bookings")
        assert resp.status_code == 200

    def test_about_page():
        resp = client.get("/about")
        assert resp.status_code == 200

    assert resp.status_code == 200
    data = resp.json()
    assert data["movie_title"] == "Интерстеллар"
    assert data["status"] == "booked"

    list_resp = client.get("/tickets")
    assert list_resp.status_code == 200
    assert any(t["seat_number"] == "A5" for t in list_resp.json())