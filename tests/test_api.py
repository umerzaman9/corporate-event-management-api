"""Tests for every endpoint, covering success and failure cases."""

import pytest

ALI = {"employee_name": "Ali Khan", "employee_email": "ali@acme.com"}
SARA = {"employee_name": "Sara", "employee_email": "sara@acme.com"}
OMAR = {"employee_name": "Omar", "employee_email": "omar@acme.com"}


# Authentication


def test_duplicate_username_is_rejected(client):
    user = {"username": "umar", "password": "StrongPass123"}
    assert client.post("/auth/register", json=user).status_code == 201
    assert client.post("/auth/register", json=user).status_code == 409


def test_wrong_password_is_rejected(client, auth):
    form = {"username": "tester", "password": "wrong-password"}
    assert client.post("/auth/token", data=form).status_code == 401


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer bad"}])
def test_changes_require_a_valid_token(client, event_id, event_data, headers):
    url = f"/events/{event_id}"
    assert client.post("/events", json=event_data, headers=headers).status_code == 401
    assert client.put(url, json=event_data, headers=headers).status_code == 401
    assert client.delete(url, headers=headers).status_code == 401


# Events


def test_create_and_read_event(client, auth, event_data):
    created = client.post("/events", json=event_data, headers=auth)
    assert created.status_code == 201
    event = created.json()
    assert client.get(f"/events/{event['id']}").json() == event
    assert client.get("/events").json() == [event]


def test_update_event(client, auth, event_id, event_data):
    body = {**event_data, "title": "New Title"}
    response = client.put(f"/events/{event_id}", json=body, headers=auth)
    assert response.status_code == 200
    assert response.json()["title"] == "New Title"


def test_delete_event(client, auth, event_id):
    client.post(f"/events/{event_id}/registrations", json=ALI)
    assert client.delete(f"/events/{event_id}", headers=auth).status_code == 204
    assert client.get(f"/events/{event_id}").status_code == 404


def test_missing_event_returns_404(client, auth, event_data):
    assert client.get("/events/999").status_code == 404
    assert client.put("/events/999", json=event_data, headers=auth).status_code == 404
    assert client.delete("/events/999", headers=auth).status_code == 404


@pytest.mark.parametrize(
    "change",
    [
        {"title": "   "},
        {"event_date": "2027-02-30"},
        {"max_capacity": 0},
        {"location": None},
    ],
)
def test_invalid_event_is_rejected(client, auth, event_data, change):
    body = {**event_data, **change}
    assert client.post("/events", json=body, headers=auth).status_code == 422


# Pagination and search


def test_pagination_and_filters(client, auth, event_data):
    for title, day in [("Python Basics", "2027-01-20"), ("Team Lunch", "2027-01-21")]:
        body = {**event_data, "title": title, "event_date": day}
        client.post("/events", json=body, headers=auth)

    def titles(params):
        return [event["title"] for event in client.get("/events", params=params).json()]

    assert titles({"skip": 1, "limit": 1}) == ["Team Lunch"]
    assert titles({"title": "python"}) == ["Python Basics"]
    assert titles({"date": "2027-01-21"}) == ["Team Lunch"]
    assert titles({"title": "%"}) == []
    assert client.get("/events", params={"limit": 0}).status_code == 422


# Registrations


def test_register_list_and_cancel(client, event_id):
    url = f"/events/{event_id}/registrations"
    created = client.post(url, json=ALI)
    assert created.status_code == 201
    assert client.get(url).json() == [created.json()]

    cancel_url = f"/registrations/{created.json()['id']}"
    assert client.delete(cancel_url).status_code == 204
    assert client.delete(cancel_url).status_code == 404
    assert client.get(url).json() == []


def test_duplicate_registration_is_rejected(client, event_id):
    url = f"/events/{event_id}/registrations"
    client.post(url, json=ALI)
    again = {**ALI, "employee_email": "ALI@acme.com"}
    assert client.post(url, json=again).status_code == 409


def test_capacity_is_enforced(client, auth, event_id, event_data):
    url = f"/events/{event_id}/registrations"
    assert client.post(url, json=ALI).status_code == 201
    assert client.post(url, json=SARA).status_code == 201
    assert client.post(url, json=OMAR).status_code == 409

    smaller = {**event_data, "max_capacity": 1}
    response = client.put(f"/events/{event_id}", json=smaller, headers=auth)
    assert response.status_code == 409


def test_register_for_missing_event(client):
    assert client.post("/events/999/registrations", json=ALI).status_code == 404
    assert client.get("/events/999/registrations").status_code == 404


def test_invalid_email_is_rejected(client, event_id):
    body = {**ALI, "employee_email": "not-an-email"}
    response = client.post(f"/events/{event_id}/registrations", json=body)
    assert response.status_code == 422
