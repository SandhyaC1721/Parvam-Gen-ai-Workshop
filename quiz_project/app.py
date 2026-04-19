from flask import Flask, render_template, request
import json
import os

app = Flask(__name__)

# 📌 Load questions
def load_questions():
    with open("questions.json", "r") as f:
        return json.load(f)["questions"]

# 📌 Load scores safely
def load_scores():
    if not os.path.exists("scores.json"):
        return {"scores": []}
    with open("scores.json", "r") as f:
        return json.load(f)

# 📌 Save score
def save_score(data):
    scores = load_scores()
    scores["scores"].append(data)

    with open("scores.json", "w") as f:
        json.dump(scores, f, indent=4)

# 🏠 Home Page
@app.route("/")
def index():
    questions = load_questions()
    return render_template("index.html", questions=questions)

# 📊 Submit Quiz
@app.route("/submit", methods=["POST"])
def submit():
    questions = load_questions()
    student = request.form.get("student")

    score = 0

    # 🔁 Loop through questions
    for i, q in enumerate(questions):
        user_answer = request.form.get(f"q{i}")
        if user_answer == q["answer"]:
            score += 1

    total = len(questions)
    result = "Pass" if score >= (total * 0.6) else "Fail"

    data = {
        "student": student,
        "score": score,
        "total": total,
        "result": result
    }

    save_score(data)

    # Show result certificate
    return render_template("results.html", scores=[data], single=True)

# 📊 View All Results
@app.route("/results")
def results():
    scores = load_scores()["scores"]
    return render_template("results.html", scores=scores, single=False)

# ❌ Delete a specific result
@app.route("/delete/<int:index>")
def delete(index):
    data = load_scores()

    if 0 <= index < len(data["scores"]):
        data["scores"].pop(index)

    # Save updated data
    with open("scores.json", "w") as f:
        json.dump(data, f, indent=4)

    return render_template("results.html", scores=data["scores"], single=False)

# ▶️ Run App
if __name__ == "__main__":
    app.run(debug=True)