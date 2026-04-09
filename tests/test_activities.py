def test_get_activities(client):
    # Arrange
    # (No setup required for read-only endpoint)

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert len(data) == 9
    for activity in data.values():
        assert "description" in activity
        assert "schedule" in activity
        assert "max_participants" in activity
        assert "participants" in activity


def test_signup_success(client):
    # Arrange
    payload = {"student": "newstudent@example.com"}

    # Act
    response = client.post("/activities/Chess%20Club/signup", json=payload)

    # Assert
    assert response.status_code == 200
    assert response.json()["message"].startswith("Signed up")


def test_signup_duplicate(client):
    # Arrange
    payload = {"student": "dup@example.com"}
    client.post("/activities/Chess%20Club/signup", json=payload)

    # Act
    response = client.post("/activities/Chess%20Club/signup", json=payload)

    # Assert
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"].lower()


def test_signup_full(client):
    # Arrange
    payloads = [{"student": f"student{i}@example.com"} for i in range(20)]
    for payload in payloads:
        client.post("/activities/Chess%20Club/signup", json=payload)

    # Act
    response = client.post("/activities/Chess%20Club/signup", json={"student": "overflow@example.com"})

    # Assert
    assert response.status_code == 400
    assert "full" in response.json()["detail"].lower()


def test_signup_invalid_activity(client):
    # Arrange
    payload = {"student": "test@example.com"}

    # Act
    response = client.post("/activities/Nonexistent/signup", json=payload)

    # Assert
    assert response.status_code == 404


def test_unregister_success(client):
    # Arrange
    signup_payload = {"student": "removeme@example.com"}
    client.post("/activities/Chess%20Club/signup", json=signup_payload)

    # Act
    response = client.post("/activities/Chess%20Club/unregister", json=signup_payload)

    # Assert
    assert response.status_code == 200
    assert "removed" in response.json()["message"].lower()


def test_unregister_not_registered(client):
    # Arrange
    payload = {"student": "notfound@example.com"}

    # Act
    response = client.post("/activities/Chess%20Club/unregister", json=payload)

    # Assert
    assert response.status_code == 400
    assert "not registered" in response.json()["detail"].lower()


def test_unregister_invalid_activity(client):
    # Arrange
    payload = {"student": "test@example.com"}

    # Act
    response = client.post("/activities/Nonexistent/unregister", json=payload)

    # Assert
    assert response.status_code == 404


def test_root_redirect(client):
    # Arrange
    # (No setup needed for root redirect)

    # Act
    response = client.get("/")

    # Assert
    assert response.status_code in (200, 307, 302)
    # Should redirect to /static/index.html or serve it
