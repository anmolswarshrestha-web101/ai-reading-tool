import os
import sqlite3
import re
import fitz

from functools import wraps
from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from database import get_connection, initialise_database
from services.local_summarizer import LocalSummarizer

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_FOLDER = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__, static_folder=FRONTEND_FOLDER, static_url_path="")
app.secret_key = os.getenv("FLASK_SECRET_KEY", "development-secret-key-change-me")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

CORS(app, supports_credentials=True)

ALLOWED_EXTENSIONS = {"pdf", "txt"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def login_required(function):
    @wraps(function)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "You must be logged in."}), 401
        return function(*args, **kwargs)
    return decorated_function


def extract_text_from_pdf(file_path):
    document = fitz.open(file_path)
    try:
        return "\n".join(page.get_text() for page in document)
    finally:
        document.close()


def extract_text_from_txt(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        return file.read()


def clean_text(text):
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def split_into_sentences(text):
    cleaned = clean_text(text)
    if not cleaned:
        return []
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]


def find_relevant_sentences(text, question, maximum_sentences=5):
    sentences = split_into_sentences(text)
    if not sentences:
        return []

    question_words = set(re.findall(r"\b[a-zA-Z0-9]{3,}\b", question.lower()))
    stop_words = {
        "what", "when", "where", "which", "who", "why", "how", "does", "did",
        "the", "this", "that", "with", "from", "about", "paper", "research",
        "tell", "explain", "can", "could", "would", "should", "are", "was",
        "were", "is", "and", "for", "you", "your"
    }
    question_words -= stop_words

    if not question_words:
        return sentences[:maximum_sentences]

    scored_sentences = []
    for index, sentence in enumerate(sentences):
        sentence_words = set(re.findall(r"\b[a-zA-Z0-9]{3,}\b", sentence.lower()))
        score = len(question_words & sentence_words)
        if score > 0:
            scored_sentences.append((score, index, sentence))

    scored_sentences.sort(key=lambda item: (-item[0], item[1]))
    return [item[2] for item in scored_sentences[:maximum_sentences]]


@app.route("/")
def home():
    return send_from_directory(FRONTEND_FOLDER, "index.html")


@app.route("/<path:filename>")
def frontend_files(filename):
    file_path = os.path.join(FRONTEND_FOLDER, filename)
    if os.path.isfile(file_path):
        return send_from_directory(FRONTEND_FOLDER, filename)
    return jsonify({"error": "Frontend file not found."}), 404


@app.route("/api")
def api():
    return jsonify({"message": "AI Reading Tool API is running."})


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No registration data received."}), 400

    username = data.get("username", "").strip()
    password = data.get("password", "")
    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400
    if len(username) < 3:
        return jsonify({"error": "Username must be at least 3 characters."}), 400
    if len(password) < 4:
        return jsonify({"error": "Password must be at least 4 characters."}), 400

    connection = get_connection()
    try:
        connection.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        connection.commit()
        return jsonify({"message": "Account created successfully."}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Username already exists."}), 409
    finally:
        connection.close()


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No login data received."}), 400

    username = data.get("username", "").strip()
    password = data.get("password", "")
    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    connection = get_connection()
    user = connection.execute(
        "SELECT id, username FROM users WHERE username = ? AND password = ?",
        (username, password)
    ).fetchone()
    connection.close()

    if user is None:
        return jsonify({"error": "Invalid username or password."}), 401

    session["user_id"] = user["id"]
    session["username"] = user["username"]
    return jsonify({
        "message": "Login successful.",
        "user": {"id": user["id"], "username": user["username"]}
    })


@app.route("/me", methods=["GET"])
@login_required
def current_user():
    return jsonify({
        "user": {"id": session["user_id"], "username": session["username"]}
    })


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully."})


@app.route("/upload", methods=["POST"])
@login_required
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file was uploaded."}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file was selected."}), 400
    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF and TXT files are supported."}), 400

    filename = secure_filename(file.filename)
    if not filename:
        return jsonify({"error": "Invalid filename."}), 400

    file_path = os.path.join(UPLOAD_FOLDER, filename)
    try:
        file.save(file_path)
        extension = filename.rsplit(".", 1)[1].lower()
        if extension == "pdf":
            extracted_text = extract_text_from_pdf(file_path)
        else:
            extracted_text = extract_text_from_txt(file_path)

        if not extracted_text.strip():
            return jsonify({"error": "The uploaded file contains no readable text."}), 400

        connection = get_connection()
        cursor = connection.execute(
            "INSERT INTO papers (filename, extracted_text) VALUES (?, ?)",
            (filename, extracted_text)
        )
        paper_id = cursor.lastrowid
        connection.commit()
        connection.close()

        return jsonify({
            "message": "File uploaded successfully.",
            "paper_id": paper_id,
            "filename": filename
        })
    except Exception as error:
        return jsonify({"error": f"Could not process the file: {str(error)}"}), 500


@app.route("/paper/<int:paper_id>", methods=["GET"])
@login_required
def get_paper(paper_id):
    connection = get_connection()
    paper = connection.execute(
        "SELECT id, filename, extracted_text, created_at FROM papers WHERE id = ?",
        (paper_id,)
    ).fetchone()
    connection.close()

    if paper is None:
        return jsonify({"error": "Paper not found."}), 404
    return jsonify({"paper": dict(paper)})


@app.route("/ask/<int:paper_id>", methods=["POST"])
@login_required
def ask_about_paper(paper_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No question was received."}), 400

    question = data.get("question", "").strip()
    if not question:
        return jsonify({"error": "Please enter a question."}), 400
    if len(question) > 1000:
        return jsonify({"error": "Question is too long. Please keep it under 1000 characters."}), 400

    connection = get_connection()
    paper = connection.execute(
        "SELECT id, filename, extracted_text FROM papers WHERE id = ?",
        (paper_id,)
    ).fetchone()
    connection.close()

    if paper is None:
        return jsonify({"error": "Paper not found."}), 404

    paper_text = paper["extracted_text"]

    try:
        summarizer = LocalSummarizer()
        if hasattr(summarizer, "answer_question"):
            answer = summarizer.answer_question(paper_text, question)
            return jsonify({
                "paper_id": paper_id,
                "question": question,
                "answer": answer,
                "source": "local_ai"
            })
    except Exception as error:
        print("Local AI question answering failed:", error)

    relevant_sentences = find_relevant_sentences(paper_text, question)
    if not relevant_sentences:
        answer = (
            "I could not find enough information in this paper to answer that question. "
            "Try asking about a specific topic, method, finding, result, or concept."
        )
    else:
        answer = "Based on the uploaded paper:\n\n" + "\n\n".join(relevant_sentences)

    return jsonify({
        "paper_id": paper_id,
        "question": question,
        "answer": answer,
        "source": "paper_search"
    })


@app.route("/session/start/<int:paper_id>", methods=["POST"])
@login_required
def start_session(paper_id):
    connection = get_connection()
    paper = connection.execute("SELECT id FROM papers WHERE id = ?", (paper_id,)).fetchone()
    if paper is None:
        connection.close()
        return jsonify({"error": "Paper not found."}), 404

    cursor = connection.execute(
        "INSERT INTO sessions (user_id, paper_id) VALUES (?, ?)",
        (session["user_id"], paper_id)
    )
    session_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return jsonify({
        "message": "Reading session started.",
        "session_id": session_id,
        "paper_id": paper_id
    })


@app.route("/session/complete/<int:session_id>", methods=["POST"])
@login_required
def complete_session(session_id):
    connection = get_connection()
    reading_session = connection.execute(
        "SELECT id FROM sessions WHERE id = ? AND user_id = ?",
        (session_id, session["user_id"])
    ).fetchone()
    if reading_session is None:
        connection.close()
        return jsonify({"error": "Reading session not found."}), 404

    connection.execute(
        "UPDATE sessions SET completed_at = CURRENT_TIMESTAMP WHERE id = ?",
        (session_id,)
    )
    connection.commit()
    connection.close()
    return jsonify({"message": "Reading session completed."})


@app.route("/summarize/<int:paper_id>", methods=["POST"])
@login_required
def summarize_paper(paper_id):
    connection = get_connection()
    paper = connection.execute(
        "SELECT id, extracted_text FROM papers WHERE id = ?",
        (paper_id,)
    ).fetchone()
    if paper is None:
        connection.close()
        return jsonify({"error": "Paper not found."}), 404

    try:
        summarizer = LocalSummarizer()
        summary = summarizer.summarize(paper["extracted_text"])
        connection.execute(
            "INSERT INTO summaries (paper_id, summary) VALUES (?, ?)",
            (paper_id, summary)
        )
        connection.commit()
        return jsonify({
            "message": "Summary generated successfully.",
            "paper_id": paper_id,
            "summary": summary
        })
    except Exception as error:
        return jsonify({"error": f"Could not generate summary: {str(error)}"}), 500
    finally:
        connection.close()


@app.route("/summaries/<int:paper_id>", methods=["GET"])
@login_required
def get_summaries(paper_id):
    connection = get_connection()
    summaries = connection.execute(
        "SELECT id, paper_id, summary, created_at FROM summaries WHERE paper_id = ? ORDER BY created_at DESC",
        (paper_id,)
    ).fetchall()
    connection.close()
    return jsonify({"summaries": [dict(summary) for summary in summaries]})


# ============================================================
# QUIZ
# ============================================================

def create_quiz_questions(paper_id):
    return [
        {
            "id": 1,
            "question": "What is the main purpose of the AI-assisted reading tool?",
            "options": [
                "To help students understand academic papers",
                "To replace university teachers",
                "To create video games",
                "To manage bank accounts"
            ],
            "correct_answer": 0
        },
        {
            "id": 2,
            "question": "What type of information can be extracted from an academic paper?",
            "options": [
                "Only the title",
                "Research methods and findings",
                "Only images",
                "Only page numbers"
            ],
            "correct_answer": 1
        },
        {
            "id": 3,
            "question": "Why are guided reading questions useful?",
            "options": [
                "They encourage active reading",
                "They delete the paper",
                "They change the author's name",
                "They remove the research"
            ],
            "correct_answer": 0
        },
        {
            "id": 4,
            "question": "What can a research methodology describe?",
            "options": [
                "How the research was conducted",
                "The user's computer password",
                "The colour of the website",
                "The student's username"
            ],
            "correct_answer": 0
        },
        {
            "id": 5,
            "question": "Why should limitations be considered when reading research?",
            "options": [
                "They help readers understand the boundaries of the findings",
                "They automatically prove the research is wrong",
                "They remove the need to read the paper",
                "They make the paper longer"
            ],
            "correct_answer": 0
        }
    ]


@app.route("/quiz/<int:paper_id>", methods=["GET"])
@login_required
def get_quiz(paper_id):
    connection = get_connection()
    paper = connection.execute("SELECT id FROM papers WHERE id = ?", (paper_id,)).fetchone()
    connection.close()
    if paper is None:
        return jsonify({"error": "Paper not found."}), 404

    questions = create_quiz_questions(paper_id)
    public_questions = [
        {"id": q["id"], "question": q["question"], "options": q["options"]}
        for q in questions
    ]
    return jsonify({"paper_id": paper_id, "questions": public_questions})


@app.route("/quiz/<int:paper_id>/submit", methods=["POST"])
@login_required
def submit_quiz(paper_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No quiz answers received."}), 400

    answers = data.get("answers", {})
    if not isinstance(answers, dict):
        return jsonify({"error": "Answers must be provided as an object."}), 400

    questions = create_quiz_questions(paper_id)
    score = 0
    for question in questions:
        submitted_answer = answers.get(str(question["id"]))
        if submitted_answer is None:
            continue
        try:
            submitted_answer = int(submitted_answer)
        except (ValueError, TypeError):
            continue
        if submitted_answer == question["correct_answer"]:
            score += 1

    total_questions = len(questions)
    session_id = data.get("session_id")

    connection = get_connection()
    cursor = connection.execute(
        "INSERT INTO quiz_results (paper_id, session_id, score, total_questions) VALUES (?, ?, ?, ?)",
        (paper_id, session_id, score, total_questions)
    )
    result_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return jsonify({
        "message": "Quiz submitted successfully.",
        "result_id": result_id,
        "paper_id": paper_id,
        "session_id": session_id,
        "score": score,
        "total_questions": total_questions
    })


@app.route("/quiz-results/<int:paper_id>", methods=["GET"])
@login_required
def quiz_results(paper_id):
    connection = get_connection()
    results = connection.execute(
        "SELECT id, paper_id, session_id, score, total_questions, created_at FROM quiz_results WHERE paper_id = ? ORDER BY created_at DESC",
        (paper_id,)
    ).fetchall()
    connection.close()
    return jsonify({"results": [dict(result) for result in results]})


@app.route("/history", methods=["GET"])
@login_required
def history():
    connection = get_connection()
    rows = connection.execute(
        """
        SELECT
            sessions.id AS session_id,
            sessions.paper_id,
            papers.filename,
            sessions.started_at,
            sessions.completed_at,
            quiz_results.score,
            quiz_results.total_questions
        FROM sessions
        JOIN papers ON sessions.paper_id = papers.id
        LEFT JOIN quiz_results ON quiz_results.session_id = sessions.id
        WHERE sessions.user_id = ?
        ORDER BY sessions.started_at DESC
        """,
        (session["user_id"],)
    ).fetchall()
    connection.close()
    return jsonify({"history": [dict(row) for row in rows]})


if __name__ == "__main__":
    initialise_database()
    print()
    print("==========================================")
    print(" AI READING TOOL BACKEND")
    print("==========================================")
    print("Frontend:", FRONTEND_FOLDER)
    print("Uploads :", UPLOAD_FOLDER)
    print("==========================================")
    print()
    app.run(host="127.0.0.1", port=5000, debug=True)
