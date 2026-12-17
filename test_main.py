from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "Кинотеатр" in response.text


def test_bookings_page():
    response = client.get("/bookings")
    assert response.status_code == 200


def test_about_page():
    response = client.get("/about")
    assert response.status_code == 200


def test_contacts_page():
    response = client.get("/contacts")
    assert response.status_code == 200


def test_stats_page():
    response = client.get("/stats")
    assert response.status_code == 200


def test_movies_api():
    response = client.get("/api/movies")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_search_movies():
    response = client.get("/api/movies?search=Матрица")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert any("Матрица" in m["title"] for m in data)


def test_create_and_get_ticket():
    resp = client.post("/tickets", json={
        "movie_title": "Интерстеллар",
        "session_id": 1,
        "seat_number": "A5",
        "customer_name": "Иван"
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["movie_title"] == "Интерстеллар"
    assert data["session_id"] == 1
    assert data["status"] == "booked"
    assert data["paid"] == "pending"

    list_resp = client.get("/tickets")
    assert list_resp.status_code == 200
    assert any(t["seat_number"] == "A5" for t in list_resp.json())


def test_pay_ticket():
    create_resp = client.post("/tickets", json={
        "movie_title": "Начало",
        "session_id": 1,
        "seat_number": "B7",
        "customer_name": "Пётр"
    })
    assert create_resp.status_code == 200
    ticket_id = create_resp.json()["id"]

    pay_resp = client.put(f"/tickets/{ticket_id}/pay")
    assert pay_resp.status_code == 200
    assert pay_resp.json()["message"] == "Билет оплачен"


def test_cancel_ticket():
    create_resp = client.post("/tickets", json={
        "movie_title": "Матрица",
        "session_id": 1,
        "seat_number": "C3",
        "customer_name": "Анна"
    })
    assert create_resp.status_code == 200
    ticket_id = create_resp.json()["id"]

    cancel_resp = client.put(f"/tickets/{ticket_id}/cancel")
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["message"] == "Билет отменён"