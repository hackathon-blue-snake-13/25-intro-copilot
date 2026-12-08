import pytest


def test_unregister_removes_only_selected_student(client):
    email = "student+chess@example.com"

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})
    activity_response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert activity_response.json()["Chess Club"]["participants"] == ["other@example.com"]


@pytest.mark.parametrize(
    ("path", "email", "detail"),
    [
        ("/activities/Unknown/signup", "other@example.com", "Activity not found"),
        (
            "/activities/Chess%20Club/signup",
            "missing@example.com",
            "Student is not signed up for this activity",
        ),
    ],
)
def test_unregister_rejects_missing_activity_or_student(client, activities, path, email, detail):
    response = client.delete(path, params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == detail
    assert activities["Chess Club"]["participants"] == [
        "student+chess@example.com",
        "other@example.com",
    ]


def test_unregister_removes_legacy_duplicate_signups(client, activities):
    activities["Chess Club"]["participants"].append("other@example.com")

    response = client.delete(
        "/activities/Chess%20Club/signup", params={"email": "other@example.com"}
    )

    assert response.status_code == 200
    assert activities["Chess Club"]["participants"] == ["student+chess@example.com"]


def test_unregister_requires_email(client, activities):
    response = client.delete("/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert len(activities["Chess Club"]["participants"]) == 2
