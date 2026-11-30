import pytest
import json
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_hello(client):
    response = client.get("/api/hello")
    assert response.status_code == 200
    assert response.get_json() == {"message": "Hello from Flask!"}


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_check_answer_stoichiometry_correct(client):
    # Mock the question data
    question_data = {
        "answer": {
            "limiting_reagent": "H2",
            "products": {"H2O": 2.0},
        }
    }

    # Simulate the backend returning the question
    with client.application.app_context():
        client.application.config["QUESTIONS"] = {"stoichiometry": question_data}

    # Send a correct answer
    response = client.post(
        "/api/check-answer",
        json={
            "topic": "stoichiometry",
            "answer": json.dumps(
                {"limiting_reagent": "H2", "products": {"H2O": 2.0}}
            ),
        },
    )
    assert response.status_code == 200
    assert response.get_json()["result"] == "correct"


def test_check_answer_stoichiometry_incorrect(client):
    # Mock the question data
    question_data = {
        "answer": {
            "limiting_reagent": "H2",
            "products": {"H2O": 2.0},
        }
    }

    # Simulate the backend returning the question
    with client.application.app_context():
        client.application.config["QUESTIONS"] = {"stoichiometry": question_data}

    # Send an incorrect answer
    response = client.post(
        "/api/check-answer",
        json={
            "topic": "stoichiometry",
            "answer": json.dumps(
                {"limiting_reagent": "O2", "products": {"H2O": 1.0}}
            ),
        },
    )
    assert response.status_code == 200
    assert response.get_json()["result"] == "incorrect"
    assert "correct_answer" in response.get_json()


def test_check_answer_invalid_format(client):
    # Send an answer with an invalid format
    response = client.post(
        "/api/check-answer",
        json={"topic": "stoichiometry", "answer": "invalid format"},
    )
    assert response.status_code == 400
    assert "Invalid answer format" in response.get_json()["error"]

    # Send an answer with missing fields
    response = client.post(
        "/api/check-answer",
        json={"topic": "stoichiometry", "answer": json.dumps({"products": {}})},
    )
    assert response.status_code == 400
    assert "Invalid format: 'limiting_reagent' must be a string." in response.get_json()[
        "error"
    ]