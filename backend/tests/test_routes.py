import pytest

from app import create_app
from app.questions import Questions
from app.routes import QUESTIONS

#This file is just a bunch of checking stuff basically don't worry about it too much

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

#Monkey patch is the way to like change the questions without messing them up
#it just kind of works
def test_check_answer_stoichiometry_correct(client, monkeypatch):
    # Mock the question data
    question_data = {
        "type": "stoichiometry",
        "answer": {
            "limiting_reagent": "H2",
            "products": {"H2O": 2.0},
        }
    }
    monkeypatch.setitem(QUESTIONS, "stoichiometry-correct", question_data)
    response = client.post(
        "/api/check-answer",
        json={"id": "stoichiometry-correct", "answer": "H2, 2"},
    )
    assert response.status_code == 200
    assert response.get_json()["result"] == "correct"


def test_check_answer_stoichiometry_incorrect(client, monkeypatch):
    question_data = {
        "type": "stoichiometry",
        "answer": {
            "limiting_reagent": "H2",
            "products": {"H2O": 2.0},
        }
    }
    monkeypatch.setitem(QUESTIONS, "stoichiometry-incorrect", question_data)
    response = client.post(
        "/api/check-answer",
        json={"id": "stoichiometry-incorrect", "answer": "O2, 1"},
    )
    assert response.status_code == 200
    assert response.get_json()["result"] == "incorrect"
    assert "correct_answer" in response.get_json()


def test_check_answer_uses_first_product_from_equation(client, monkeypatch):
    question_data = {
        "answer": {
            "limiting_reagent": "C3H8",
            "products": {"CO2": 3.0, "H2O": 4.0},
        },
        "type": "stoichiometry",
    }
    monkeypatch.setitem(QUESTIONS, "first-product-question", question_data)

    response = client.post(
        "/api/check-answer",
        json={"id": "first-product-question", "answer": "C3H8, 3"},
    )

    assert response.status_code == 200
    assert response.get_json()["result"] == "correct"


def test_stoichiometry_calculates_moles_from_balanced_ratios(monkeypatch):
    monkeypatch.setattr(
        "app.questions.random.choice",
        lambda reactions: next(
            reaction
            for reaction in reactions
            if reaction["reactants"] == {"C3H8": 1, "O2": 5}
        ),
    )
    amounts = iter([2, 6])
    monkeypatch.setattr("app.questions.random.randint", lambda _minimum, _maximum: next(amounts))

    question_data = Questions.stoichiometry()

    assert "C3H8 + 5O2 -> 3CO2 + 4H2O" in question_data["question"]
    assert question_data["answer"] == {
        "limiting_reagent": "O2",
        "products": {"CO2": 3.6, "H2O": 4.8},
    }


def test_balancing_question_uses_randomly_selected_equation(monkeypatch):
    monkeypatch.setattr("app.questions.random.choice", lambda equations: equations[-1])

    question_data = Questions.balancing()

    assert question_data["type"] == "balancing"
    assert "NaOH + H2SO4 -> Na2SO4 + H2O" in question_data["question"]
    assert question_data["answer"] == "2NaOH + H2SO4 -> Na2SO4 + 2H2O"


def test_molarity_question_uses_randomized_solute_and_values(monkeypatch):
    monkeypatch.setattr("app.questions.random.choice", lambda solutes: solutes[-1])
    amounts = iter([3, 4])
    monkeypatch.setattr("app.questions.random.randint", lambda _minimum, _maximum: next(amounts))

    question_data = Questions.molarity()

    assert question_data["type"] == "molarity"
    assert "3 moles of glucose" in question_data["question"]
    assert "4 liters" in question_data["question"]
    assert question_data["answer"] == "0.75"

def test_thermal_equilibrium_question_uses_mendeleev_specific_heat(monkeypatch):
    monkeypatch.setattr("app.questions.random.choice", lambda metals: "Al")
    amounts = iter([50, 100, 100, 20])
    monkeypatch.setattr("app.questions.random.randint", lambda _minimum, _maximum: next(amounts))

    question_data = Questions.thermal_equilibrium()

    assert question_data["type"] == "thermal_equilibrium"
    assert "Aluminum" in question_data["question"]
    assert "specific heat 0.897 J/(g·°C)" in question_data["question"]
    assert "round to the nearest whole degree Celsius" in question_data["question"]
    assert question_data["answer"] == "28"

def test_check_answer_balancing_accepts_spaces_arrow_and_coefficient_one(client, monkeypatch):
    question_data = {"type": "balancing", "answer": "N2 + 3H2 -> 2NH3"}
    monkeypatch.setitem(QUESTIONS, "balancing-question", question_data)

    response = client.post(
        "/api/check-answer",
        json={"id": "balancing-question", "answer": "1 N2 + 3 H2 → 2 NH3"},
    )

    assert response.status_code == 200
    assert response.get_json()["result"] == "correct"


def test_check_answer_balancing_rejects_unbalanced_equation(client, monkeypatch):
    question_data = {"type": "balancing", "answer": "2H2 + O2 -> 2H2O"}
    monkeypatch.setitem(QUESTIONS, "balancing-incorrect", question_data)

    response = client.post(
        "/api/check-answer",
        json={"id": "balancing-incorrect", "answer": "H2 + O2 -> H2O"},
    )

    assert response.status_code == 200
    assert response.get_json()["result"] == "incorrect"


def test_check_answer_molarity_accepts_numeric_answer(client, monkeypatch):
    question_data = {"type": "molarity", "answer": "0.25"}
    monkeypatch.setitem(QUESTIONS, "molarity-question", question_data)

    response = client.post(
        "/api/check-answer",
        json={"id": "molarity-question", "answer": "0.25"},
    )

    assert response.status_code == 200
    assert response.get_json()["result"] == "correct"


def test_check_answer_molarity_rejects_non_numeric_answer(client, monkeypatch):
    question_data = {"type": "molarity", "answer": "0.25"}
    monkeypatch.setitem(QUESTIONS, "molarity-invalid", question_data)

    response = client.post(
        "/api/check-answer",
        json={"id": "molarity-invalid", "answer": "one quarter"},
    )

    assert response.status_code == 400
    assert "Enter the molarity as a number" in response.get_json()["error"]

def test_check_answer_thermal_equilibrium_accepts_numeric_answer(client, monkeypatch):
    question_data = {"type": "thermal_equilibrium", "answer": "28"}
    monkeypatch.setitem(QUESTIONS, "thermal-equilibrium-question", question_data)

    response = client.post(
        "/api/check-answer",
        json={"id": "thermal-equilibrium-question", "answer": "28"},
    )

    assert response.status_code == 200
    assert response.get_json()["result"] == "correct"

def test_check_answer_thermal_equilibrium_rejects_non_numeric_answer(client, monkeypatch):
    question_data = {"type": "thermal_equilibrium", "answer": "28"}
    monkeypatch.setitem(QUESTIONS, "thermal-equilibrium-invalid", question_data)

    response = client.post(
        "/api/check-answer",
        json={"id": "thermal-equilibrium-invalid", "answer": "about 28 degrees"},
    )

    assert response.status_code == 400
    assert "Enter the final temperature as a number" in response.get_json()["error"]

def test_check_answer_invalid_format(client, monkeypatch):
    question_data = {
        "type": "stoichiometry",
        "answer": {"limiting_reagent": "H2", "products": {"H2O": 2.0}},
    }
    monkeypatch.setitem(QUESTIONS, "invalid-format-question", question_data)
    response = client.post(
        "/api/check-answer",
        json={"id": "invalid-format-question", "answer": "invalid format"},
    )
    assert response.status_code == 400
    assert "Invalid answer format" in response.get_json()["error"]

    response = client.post(
        "/api/check-answer",
        json={"id": "invalid-format-question", "answer": "H2"},
    )
    assert response.status_code == 400
    assert "Invalid answer format" in response.get_json()["error"]