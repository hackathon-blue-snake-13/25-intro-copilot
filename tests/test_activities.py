def test_root_redirects_to_frontend(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_details(client, activities):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == activities


def test_signup_adds_participant(client):
    email = "new+chess@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})
    activity_response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert activity_response.json()["Chess Club"]["participants"] == [
        "student+chess@example.com",
        "other@example.com",
        email,
    ]


def test_signup_rejects_duplicate(client, activities):
    email = "other@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities["Chess Club"]["participants"] == [
        "student+chess@example.com",
        "other@example.com",
    ]


def test_signup_rejects_unknown_activity(client, activities):
    response = client.post(
        "/activities/Unknown/signup", params={"email": "new@example.com"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert len(activities["Chess Club"]["participants"]) == 2


def test_signup_requires_email(client, activities):
    response = client.post("/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert len(activities["Chess Club"]["participants"]) == 2
