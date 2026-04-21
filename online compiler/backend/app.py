from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess
import tempfile
import os

# ✅ FIRST create app
app = Flask(__name__)
CORS(app)

# ---------------- HOME ----------------
@app.route("/")
def home():
    return "Backend is running"

# ---------------- RUN API ----------------
@app.route("/run", methods=["POST"])
def run():
    data = request.get_json()

    code = data.get("code", "")
    language = data.get("language", "")

    try:
        if language == "python":
            result = subprocess.run(
                ["python", "-c", code],
                capture_output=True,
                text=True,
                timeout=5
            )

        elif language == "javascript":
            with tempfile.NamedTemporaryFile(delete=False, suffix=".js") as f:
                f.write(code.encode())
                file_path = f.name

            result = subprocess.run(
                ["node", file_path],
                capture_output=True,
                text=True,
                timeout=5
            )

            os.remove(file_path)

        elif language == "java":
            with tempfile.TemporaryDirectory() as tmp:
                file_path = os.path.join(tmp, "Main.java")

                with open(file_path, "w") as f:
                    f.write(code)

                compile = subprocess.run(
                    ["javac", file_path],
                    capture_output=True,
                    text=True,
                    cwd=tmp
                )

                if compile.returncode != 0:
                    return jsonify({"output": "", "error": compile.stderr})

                run = subprocess.run(
                    ["java", "-cp", tmp, "Main"],
                    capture_output=True,
                    text=True
                )

                return jsonify({
                    "output": run.stdout,
                    "error": run.stderr
                })

        else:
            return jsonify({"output": "", "error": "Unsupported language"})

        return jsonify({
            "output": result.stdout,
            "error": result.stderr
        })

    except Exception as e:
        return jsonify({"output": "", "error": str(e)})


# ---------------- START SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)