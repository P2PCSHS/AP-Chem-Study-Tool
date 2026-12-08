"""API routes.

Add new endpoints here, or create more blueprints as the project grows.
"""

from flask import Blueprint, jsonify, request
import json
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


@api.post("/check-answer")
def check_answer():
    """Check the answer sent from the frontend."""
    data = request.get_json()

    "debugging"
    print("data",data)

    question_id = data.get("id")
    user_answer = data.get("answer")

    if not question_id or not user_answer:
        """Debugging print statement"""
        print("fail:no id or answer")
        return jsonify({"error": "Missing question ID or answer"}), 400

    # Retrieve the question from memory
    question_data = QUESTIONS.get(question_id)
    if not question_data:
        
        """debugging"""
        print("fail: bad question id")

        return jsonify({"error": "Invalid question ID"}), 400

    # Get the correct answer
    correct_answer = question_data["answer"]

    # Parse the user's answer
    try:
        parts=user_answer.split(",")
        user_answer={
            "limiting_reagent":parts[0],
            "products":{
                "H2O":float(parts[1])
            }
        }
    except json.JSONDecodeError:
        """debugging"""
        print("fail:bad answer format")
        return jsonify({"error": "Invalid answer format"}), 400

    # Validate the user's answer
    validation_error = validate_user_answer(question_data["type"], user_answer)
    if validation_error:
        """debugging"""
        print("fail:", validation_error)
        return jsonify({"error": validation_error}), 400

    # Compare the user's answer with the correct answer
    limiting_correct=(
        user_answer["limiting_reagent"].strip().lower()
        ==
        correct_answer["limiting_reagent"].strip().lower()
    )
    products_correct=all(
        abs(user_answer["products"].get(k, 0) - v) < 0.01
            for k, v in correct_answer["products"].items()
    )    


    """Debugging print statements"""
    print("User answer:", user_answer)

    print("Correct answer:", correct_answer)
    print("Limiting correct:", limiting_correct)
    print("Products correct:", products_correct)
    if limiting_correct and products_correct:
        return jsonify({"result": "correct"})
    else:
        return jsonify({
            "result": "incorrect", 
            "correct_answer": correct_answer, 
            "limiting_reagent_correct":limiting_correct, 
            "products_correct":products_correct
        })