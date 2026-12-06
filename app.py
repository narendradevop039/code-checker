from flask import Flask, request, jsonify, render_template
import ast, subprocess, sys, tempfile, os, re

app = Flask(__name__)

# Common errors  solutions
HINTS = {
    "SyntaxError": "There is a syntax mistake. Check if you forgot a colon (:), or left a bracket ( ) [ ] { } or quote \" \" unclosed.",
    "IndentationError": "The spacing (indentation) is wrong. Use 4 spaces after if/for/def/while, and do not mix tabs and spaces.",
    "NameError": "A variable or function is not defined. Check the spelling, or define it before using it.",
    "TypeError": "You are using the wrong type of data. For example, you cannot add a number and a string. Use str() or int() to convert.",
    "ValueError": "The value is not of the right type. For example, int('abc') will not work.",
    "ZeroDivisionError": "You are dividing a number by zero. Check that the divisor is not 0 before dividing.",
    "IndexError": "You are accessing an index outside the list. Check len(list) first.",
    "KeyError": "This key does not exist in the dictionary. Use dict.get('key') instead.",
    "ModuleNotFoundError": "The module is not installed. Run in terminal: pip install module_name",
    "ImportError": "The import is wrong. Check the module or function name.",
    "AttributeError": "This object does not have that method or attribute. Check the spelling and the type.",
    "FileNotFoundError": "The file was not found. Check the file name and path.",
}

def get_hint(error_type):
    return HINTS.get(error_type, "Read the error message carefully and check the code around the line shown.")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/check", methods=["POST"])
def check():
    code = request.json.get("code", "")

    if not code.strip():
        return jsonify({"status": "empty", "message": "Please write some code first!"})

    # Step A: Syntax check (code run kiye bina)
    try:
        ast.parse(code)
    except SyntaxError as e:
        return jsonify({
            "status": "error",
            "type": type(e).__name__,
            "line": e.lineno,
            "message": e.msg,
            "solution": get_hint(type(e).__name__),
        })

    # Step B: Code run karke runtime error check
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
        path = f.name

    try:
        result = subprocess.run(
            [sys.executable, path],
            capture_output=True, text=True, timeout=5
        )
    except subprocess.TimeoutExpired:
        return jsonify({
            "status": "error", "type": "Timeout", "line": None,
            "message": "The code ran for more than 5 seconds.",
            "solution": "Is there an infinite loop? Check your while loop condition.",
        })
    finally:
        os.remove(path)

    if result.returncode == 0:
        return jsonify({"status": "ok", "output": result.stdout})

    # Error ki last line se type aur message nikalo
    lines = result.stderr.strip().split("\n")
    last = lines[-1]
    error_type = last.split(":")[0].strip()
    message = last.split(":", 1)[1].strip() if ":" in last else last

    line_match = re.findall(r'line (\d+)', result.stderr)
    line_no = int(line_match[-1]) if line_match else None

    return jsonify({
        "status": "error", "type": error_type, "line": line_no,
        "message": message, "solution": get_hint(error_type),
    })

if __name__ == "__main__":
    app.run(debug=True)