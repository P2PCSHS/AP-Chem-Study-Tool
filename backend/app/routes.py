from flask import Blueprint, jsonify, request
from app.questions import Questions

api = Blueprint("api", __name__)

@api.get("/hello")
def hello():
    return jsonify({"message": "Hello from Flask!"})

@api.get("/health")
def health():
    return jsonify({"status": "ok"})

@api.get("/question/<topic>")
def get_question(topic):
    question_data = Questions.get_question(topic)
    if "error" in question_data:
        return jsonify(question_data), 400
    return jsonify(question_data)

@api.post("/check-answer")
def check_answer():
    data = request.get_json()
    topic = data.get("topic")
    answer = data.get("answer")
    question = data.get("question")  # Get the submitted question details

    if not topic or not answer or not question:
        return jsonify({"error": "Missing topic, answer, or question"}), 400

    correct_answer = question["answer"]  # Use the submitted question's answer

    if topic == "stoichiometry":
        try:
            # Normalize user input and correct answer
            user_equation, user_products = map(str.strip, answer.split(";"))
            user_products = eval(user_products)  # Convert string to dictionary
            correct_equation = correct_answer["balanced_equation"].strip()
            correct_products = correct_answer["products"]

            if user_equation == correct_equation and user_products == correct_products:
                return jsonify({"result": "correct"})
        except Exception as e:
            print(f"Error parsing answer: {e}")  # Debugging log for errors
        return jsonify({
            "result": "incorrect",
            "correct_answer": f"Balanced equation: {correct_answer['balanced_equation']}, "
                              f"Products: {correct_answer['products']}"
        })

    if topic == "balancing" or topic == "molarity":
        if answer.strip() == correct_answer.strip():
            return jsonify({"result": "correct"})
        else:
            return jsonify({"result": "incorrect", "correct_answer": correct_answer})

    return jsonify({"error": "Unsupported topic"}), 400