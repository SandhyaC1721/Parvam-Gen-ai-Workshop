import subprocess
import tempfile
import os

def run_code(code, language):
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            if language == "python":
                file_path = os.path.join(tmpdir, "main.py")
                with open(file_path, "w") as f:
                    f.write(code)

                result = subprocess.run(
                    ["python", file_path],
                    capture_output=True,
                    text=True,
                    timeout=5
                )

            elif language == "javascript":
                file_path = os.path.join(tmpdir, "main.js")
                with open(file_path, "w") as f:
                    f.write(code)

                result = subprocess.run(
                    ["node", file_path],
                    capture_output=True,
                    text=True,
                    timeout=5
                )

            else:
                return "", "Unsupported language"

            return result.stdout, result.stderr

    except subprocess.TimeoutExpired:
        return "", "Execution timed out"
    except Exception as e:
        return "", str(e)