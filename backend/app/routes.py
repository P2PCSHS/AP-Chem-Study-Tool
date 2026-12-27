"""API routes.

Add new endpoints here, or create more blueprints as the project grows.
"""

from flask import Blueprint, jsonify, request

from app.questions import Questions

api = Blueprint("api", __name__)

# In-memory storage for questions
QUESTIONS = {}
QUESTION_COUNTER = 0  # Global counter for assigning unique IDs to questions


@api.get("/hello")
def hello():
    """Simple test endpoint."""
    return jsonify({"message": "Hello from Flask!"})


@api.get("/health")
def health():
    """Used by Docker and the deploy script to check the backend is up."""
    return jsonify({"status": "ok"})


@api.get("/question/<topic>")
def get_question(topic):
    """Send a question based on the selected topic."""
    global QUESTION_COUNTER  # Use the global counter to assign IDs
    question_data = Questions.get_question(topic)
    if "error" in question_data:
        return jsonify(question_data), 400

    # Increment the counter and assign the ID
    QUESTION_COUNTER += 1
    question_id = str(QUESTION_COUNTER)
    QUESTIONS[question_id] = question_data

    # Return the question (without the answer) and its ID
    return jsonify({"id": question_id, "question": question_data["question"]})


def validate_user_answer(topic, user_answer):
    """Validate the format of the user's answer based on the topic."""
    if topic == "stoichiometry":
        if not isinstance(user_answer.get("limiting_reagent"), str):
            return "Invalid format: 'limiting_reagent' must be a string."
        if not isinstance(user_answer.get("products"), dict):
            return "Invalid format: 'products' must be a dictionary."
        if not all(isinstance(v, (int, float)) for v in user_answer["products"].values()):
            return "Invalid format: 'products' values must be numbers."
    return None


def normalize_equation(equation):
    """Normalize spaces, arrows, and explicit coefficient-one terms."""
    sides = equation.replace("→", "->").split("->")
    if len(sides) != 2:
        return "".join(equation.split())

    normalized_sides = []
    for side in sides:
        terms = []
        for term in side.split("+"):
            term = "".join(term.split())
            if term.startswith("1") and len(term) > 1 and (
                term[1].isupper() or term[1] == "("
            ):
                term = term[1:]
            terms.append(term)
        normalized_sides.append("+".join(terms))
    return "->".join(normalized_sides)


@api.post("/check-answer")
def check_answer():
    """Check the answer sent from the frontend."""
    data = request.get_json()

    question_id = data.get("id")
    user_answer = data.get("answer")

    if not question_id or not isinstance(user_answer, str) or not user_answer.strip():
        return jsonify({"error": "Missing question ID or answer"}), 400

    # Retrieve the question from memory
    question_data = QUESTIONS.get(question_id)
    if not question_data:
        
        """debugging"""
        print("fail: bad question id")

        return jsonify({"error": "Invalid question ID"}), 400

    correct_answer = question_data["answer"]
    topic = question_data["type"]
    incorrect_response = {"result": "incorrect", "correct_answer": correct_answer}

    if topic == "stoichiometry":
        first_product = next(iter(correct_answer["products"]))
        parts = [part.strip() for part in user_answer.split(",")]
        if len(parts) != 2 or not parts[0]:
            return jsonify({
                "error": "Invalid answer format. Use 'limiting reagent, moles of first product'."
            }), 400
        try:
            parsed_answer = {
                "limiting_reagent": parts[0],
                "products": {first_product: float(parts[1])},
            }
        except ValueError:
            return jsonify({"error": "Invalid answer format"}), 400

        validation_error = validate_user_answer(topic, parsed_answer)
        if validation_error:
            return jsonify({"error": validation_error}), 400

        limiting_correct = (
            parsed_answer["limiting_reagent"].lower()
            == correct_answer["limiting_reagent"].strip().lower()
        )
        products_correct = (
            abs(
                parsed_answer["products"][first_product]
                - correct_answer["products"][first_product]
            )
            < 0.01
        )
        is_correct = limiting_correct and products_correct
        incorrect_response.update(
            {
                "limiting_reagent_correct": limiting_correct,
                "products_correct": products_correct,
            }
        )
    elif topic == "balancing":
        is_correct = normalize_equation(user_answer) == normalize_equation(correct_answer)
    elif topic == "molarity":
        try:
            submitted_molarity = float(user_answer.strip())
        except ValueError:
            return jsonify({"error": "Enter the molarity as a number in M."}), 400
        is_correct = abs(submitted_molarity - float(correct_answer)) < 0.01
    elif topic == "thermal_equilibrium":
        try:
            submitted_temp = float(user_answer.strip())
        except ValueError:
            return jsonify({"error": "Enter the final temperature as a number in °C."}), 400
        is_correct = abs(submitted_temp - float(correct_answer)) < 0.01
    else:
        return jsonify({"error": "Unsupported question type"}), 400

    if is_correct:
        return jsonify({"result": "correct"})
    return jsonify(incorrect_response)