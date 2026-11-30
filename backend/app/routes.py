"""API routes.

Add new endpoints here, or create more blueprints as the project grows.
"""

from flask import Blueprint, jsonify, request
import json

from app.questions import Questions

api = Blueprint("api", __name__)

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
    question_data = Questions.get_question(topic)
    if "error" in question_data:
        return jsonify(question_data), 400
    return jsonify(question_data)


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


@api.post("/check-answer")
def check_answer():
    """Check the answer sent from the frontend."""
    data = request.get_json()
    topic = data.get("topic")
    answer = data.get("answer")

    if not topic or not answer:
        return jsonify({"error": "Missing topic or answer"}), 400

    # Get the correct answer from the generated question
    question_data = Questions.get_question(topic)
    correct_answer = question_data.get("answer")

    if not correct_answer:
        return jsonify({"error": "Invalid topic"}), 400

    # Normalize and compare answers
    if topic == "stoichiometry":
        try:
            # Parse the user's answer
            user_answer = json.loads(answer)

            # Validate the user's answer format
            validation_error = validate_user_answer(topic, user_answer)
            if validation_error:
                return jsonify({"error": validation_error}), 400

            # Extract correct values
            correct_products = correct_answer["products"]
            correct_limiting_reagent = correct_answer["limiting_reagent"]

            # Compare limiting reagent and product amounts
            if (
                user_answer["limiting_reagent"].strip().lower()
                == correct_limiting_reagent.strip().lower()
                and all(
                    abs(user_answer["products"].get(k, 0) - v) < 0.01
                    for k, v in correct_products.items()
                )
            ):
                return jsonify({"result": "correct"})
            else:
                return jsonify(
                    {
                        "result": "incorrect",
                        "correct_answer": correct_answer,
                    }
                )
        except (ValueError, KeyError) as e:
            return jsonify({"error": f"Invalid answer format: {e}"}), 400

    # Other topics (direct comparison)
    if answer.strip().lower() == correct_answer.strip().lower():
        return jsonify({"result": "correct"})
    else:
        return jsonify({"result": "incorrect", "correct_answer": correct_answer})