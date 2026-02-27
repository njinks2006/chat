from flask import Flask, render_template, request, redirect, session, jsonify, send_from_directory
import json
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "secretkey123"

# -----------------------------
# USER + MESSAGE LOADING
# -----------------------------

def load_users():
    with open("users.json", "r") as f:
        return json.load(f)

def load_messages():
    if not os.path.exists("messages.json"):
        return []
    with open("messages.json", "r") as f:
        return json.load(f)

def save_messages(messages):
    with open("messages.json", "w") as f:
        json.dump(messages, f, indent=4)

# -----------------------------
# IMAGE UPLOAD SETTINGS
# -----------------------------

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Make sure uploads folder exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# -----------------------------
# ROUTES
# -----------------------------

@app.route("/")
def home():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    users = load_users()

    if username in users and users[username]["password"] == password:
        session["user"] = username
        session["admin"] = users[username]["admin"]
        return redirect("/chat")
    else:
        return "Invalid login"

@app.route("/chat")
def chat():
    if "user" not in session:
        return redirect("/")
    return render_template("chat.html", user=session["user"])

@app.route("/send_message", methods=["POST"])
def send_message():
    data = request.get_json()
    messages = load_messages()

    messages.append({
        "user": data["user"],
        "text": data["text"]
    })

    save_messages(messages)
    return {"status": "ok"}

@app.route("/get_messages")
def get_messages():
    return load_messages()

@app.route("/admin")
def admin():
    if "user" not in session or not session["admin"]:
        return "Access denied"
    messages = load_messages()
    users = load_users()
    return render_template("admin.html", messages=messages, users=users)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# -----------------------------
# IMAGE UPLOAD ROUTE
# -----------------------------

@app.route("/upload_image", methods=["POST"])
def upload_image():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        return jsonify({"url": f"/uploads/{filename}"}), 200

    return jsonify({"error": "File type not allowed"}), 400

# -----------------------------
# SERVE UPLOADED FILES
# -----------------------------

@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# -----------------------------
# RUN APP
# -----------------------------

if __name__ == "__main__":
    app.run(debug=True)
