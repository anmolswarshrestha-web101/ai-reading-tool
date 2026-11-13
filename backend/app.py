from multiprocessing.dummy import connection
import os
import random
import sqlite3
import re

import fitz

from functools import wraps

from flask import (
    Flask,
    request,
    jsonify,
    session,
    send_from_directory
)

from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from database import (
    get_connection,
    initialise_database
)

from services.local_summarizer import LocalSummarizer
from services.openai_summarizer import OpenAISummarizer

from section_detector import (
    detect_sections,
    create_guided_reading
)


# ============================================================
# ENVIRONMENT
# ============================================================

load_dotenv()


# ============================================================
# DIRECTORIES
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

FRONTEND_FOLDER = os.path.abspath(
    os.path.join(
        BASE_DIR,
        "..",
        "frontend"
    )
)

UPLOAD_FOLDER = os.path.join(
    BASE_DIR,
    "uploads"
)

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


# ============================================================
# FLASK APPLICATION
# ============================================================

app = Flask(
    __name__,
    static_folder=FRONTEND_FOLDER,
    static_url_path=""
)

app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "development-secret-key-change-this"
)

app.config["PERMANENT_SESSION_LIFETIME"] = 60 * 60 * 24 * 30

app.config["MAX_CONTENT_LENGTH"] = (
    20 * 1024 * 1024
)

CORS(
    app,
    resources={
        r"/*": {
            "origins": [
                "http://localhost:5173",
                "http://127.0.0.1:5173",
                "http://localhost:5174",
                "http://127.0.0.1:5174"
            ]
        }
    },
    supports_credentials=True
)


# ============================================================
# CONFIGURATION
# ============================================================

ALLOWED_EXTENSIONS = {
    "pdf",
    "txt"
}


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def allowed_file(filename):

    return (
        "." in filename
        and
        filename.rsplit(
            ".",
            1
        )[1].lower()
        in ALLOWED_EXTENSIONS
    )


def login_required(function):

    @wraps(function)
    def decorated_function(
        *args,
        **kwargs
    ):

        if "user_id" not in session:

            return jsonify({
                "error": "Authentication required."
            }), 401

        return function(
            *args,
            **kwargs
        )

    return decorated_function


def get_current_user_id():

    return session.get("user_id")


def get_paper_for_user(
    connection,
    paper_id,
    user_id
):

    return connection.execute(
        """
        SELECT *
        FROM papers
        WHERE id = ?
        AND user_id = ?
        """,
        (
            paper_id,
            user_id
        )
    ).fetchone()


def get_session_for_user(
    connection,
    session_id,
    user_id
):

    return connection.execute(
        """
        SELECT *
        FROM sessions
        WHERE id = ?
        AND user_id = ?
        """,
        (
            session_id,
            user_id
        )
    ).fetchone()


# ============================================================
# TEXT EXTRACTION
# ============================================================

def extract_text_from_pdf(file_path):

    document = fitz.open(
        file_path
    )

    pages = []

    for page in document:

        text = page.get_text()

        if text:

            pages.append(text)

    document.close()

    return "\n\n".join(pages)


def extract_text_from_txt(file_path):

    with open(
        file_path,
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as file:

        return file.read()


# ============================================================
# TEXT PROCESSING
# ============================================================

def clean_text(text):

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def split_into_sentences(text):

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def find_relevant_sentences(
    text,
    question,
    limit=5
):

    sentences = split_into_sentences(
        text
    )

    question_words = set(
        re.findall(
            r"\b[a-zA-Z]{4,}\b",
            question.lower()
        )
    )

    scored = []

    for sentence in sentences:

        sentence_words = set(
            re.findall(
                r"\b[a-zA-Z]{4,}\b",
                sentence.lower()
            )
        )

        score = len(
            question_words.intersection(
                sentence_words
            )
        )

        if score > 0:

            scored.append(
                (
                    score,
                    sentence
                )
            )

    scored.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        sentence
        for score, sentence
        in scored[:limit]
    ]


# ============================================================
# FRONTEND
# ============================================================

@app.route("/")
def index():

    return send_from_directory(
        FRONTEND_FOLDER,
        "index.html"
    )


@app.route("/<path:filename>")
def frontend_files(filename):

    requested_file = os.path.join(
        FRONTEND_FOLDER,
        filename
    )

    if os.path.isfile(
        requested_file
    ):

        return send_from_directory(
            FRONTEND_FOLDER,
            filename
        )

    return send_from_directory(
        FRONTEND_FOLDER,
        "index.html"
    )


# ============================================================
# API TEST
# ============================================================

@app.route("/api")
def api_test():

    return jsonify({
        "message":
            "AI-Assisted Academic Reading Tool API is running."
    })


# ============================================================
# REGISTER
# ============================================================

@app.route(
    "/register",
    methods=["POST"]
)
def register():

    data = request.get_json(
        silent=True
    ) or {}

    username = (
        data.get("username")
        or ""
    ).strip()

    password = (
        data.get("password")
        or ""
    )

    remember = bool(
    data.get("remember", False)
)

    if not username:

        return jsonify({
            "error":
                "Username is required."
        }), 400

    if not password:

        return jsonify({
            "error":
                "Password is required."
        }), 400

    if len(password) < 6:

        return jsonify({
            "error":
                "Password must be at least 6 characters."
        }), 400

    connection = get_connection()

    try:

        connection.execute(
            """
            INSERT INTO users (
                username,
                password
            )
            VALUES (?, ?)
            """,
            (
                username,
                password
            )
        )

        connection.commit()

    except sqlite3.IntegrityError:

        connection.close()

        return jsonify({
            "error":
                "Username already exists."
        }), 409

    connection.close()

    return jsonify({
        "message":
            "Registration successful."
    }), 201


# ============================================================
# LOGIN
# ============================================================

@app.route(
    "/login",
    methods=["POST"]
)
def login():

    data = request.get_json(
        silent=True
    ) or {}

    remember = bool(data.get("remember", False))

    username = (
        data.get("username")
        or ""
    ).strip()

    password = (
        data.get("password")
        or ""
    )

    connection = get_connection()

    user = connection.execute(
        """
        SELECT *
        FROM users
        WHERE username = ?
        AND password = ?
        """,
        (
            username,
            password
        )
    ).fetchone()

    connection.close()

    if not user:

        return jsonify({
            "error":
                "Invalid username or password."
        }), 401

    session.clear()

    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session.permanent = remember

    return jsonify({
        "message":
            "Login successful.",

        "user": {
            "id":
                user["id"],

            "username":
                user["username"]
        }
    })


# ============================================================
# CURRENT USER
# ============================================================

@app.route(
    "/me",
    methods=["GET"]
)
@login_required
def current_user():

    return jsonify({
        "user": {
            "id":
                session["user_id"],

            "username":
                session["username"]
        }
    })


# ============================================================
# LOGOUT
# ============================================================

@app.route(
    "/logout",
    methods=["POST"]
)
def logout():

    session.clear()

    return jsonify({
        "message":
            "Logged out successfully."
    })


# ============================================================
# UPLOAD PAPER
# ============================================================

@app.route(
    "/upload",
    methods=["POST"]
)
@login_required
def upload_file():

    if "file" not in request.files:

        return jsonify({
            "error":
                "No file provided."
        }), 400

    file = request.files["file"]

    if not file.filename:

        return jsonify({
            "error":
                "No file selected."
        }), 400

    if not allowed_file(
        file.filename
    ):

        return jsonify({
            "error":
                "Only PDF and TXT files are allowed."
        }), 400

    original_filename = secure_filename(
        file.filename
    )

    if not original_filename:

        return jsonify({
            "error":
                "Invalid filename."
        }), 400

    user_id = get_current_user_id()

    base_name, extension = os.path.splitext(
        original_filename
    )

    unique_filename = (
        f"user_{user_id}_"
        f"{base_name}_"
        f"{os.urandom(8).hex()}"
        f"{extension}"
    )

    file_path = os.path.join(
        UPLOAD_FOLDER,
        unique_filename
    )

    file.save(file_path)

    try:

        if extension.lower() == ".pdf":

            extracted_text = extract_text_from_pdf(
                file_path
            )

        else:

            extracted_text = extract_text_from_txt(
                file_path
            )

        extracted_text = clean_text(
            extracted_text
        )

        if not extracted_text:

            if os.path.exists(file_path):
                os.remove(file_path)

            return jsonify({
                "error":
                    "The uploaded file contains no readable text."
            }), 400

        connection = get_connection()

        cursor = connection.execute(
            """
            INSERT INTO papers (
                user_id,
                filename,
                extracted_text
            )
            VALUES (?, ?, ?)
            """,
            (
                user_id,
                original_filename,
                extracted_text
            )
        )

        connection.commit()

        new_paper_id = cursor.lastrowid

        connection.close()

        return jsonify({
            "message":
                "File uploaded successfully.",

            "paper_id":
                new_paper_id,

            "filename":
                original_filename,

            "text":
                extracted_text
        }), 201

    except Exception as error:

        if os.path.exists(file_path):
            os.remove(file_path)

        print(
            "Upload error:",
            error
        )

        return jsonify({
            "error":
                "Could not process the uploaded file."
        }), 500


# ============================================================
# GET PAPER
# ============================================================

@app.route(
    "/paper/<int:paper_id>",
    methods=["GET"]
)
@login_required
def get_paper(paper_id):

    connection = get_connection()

    paper = get_paper_for_user(
        connection,
        paper_id,
        get_current_user_id()
    )

    connection.close()

    if not paper:

        return jsonify({
            "error":
                "Paper not found."
        }), 404

    return jsonify({
        "paper": {
            "id":
                paper["id"],

            "filename":
                paper["filename"],

            "extracted_text":
                paper["extracted_text"],

            "created_at":
                paper["created_at"]
        }
    })


# ============================================================
# GUIDED READING
# ============================================================

@app.route(
    "/guided-reading/<int:paper_id>",
    methods=["GET"]
)
@login_required
def guided_reading(paper_id):

    connection = get_connection()

    paper = get_paper_for_user(
        connection,
        paper_id,
        get_current_user_id()
    )

    connection.close()

    if not paper:

        return jsonify({
            "error":
                "Paper not found."
        }), 404

    try:

        sections = detect_sections(
            paper["extracted_text"]
        )

        guided = create_guided_reading(
            sections
        )

        return jsonify({
            "paper_id":
                paper_id,

            "guided_reading":
                guided
        })

    except Exception as error:

        print(
            "Guided reading error:",
            error
        )

        return jsonify({
            "error":
                "Could not create guided reading."
        }), 500


# ============================================================
# ASK QUESTION ABOUT PAPER
# ============================================================

@app.route(
    "/ask/<int:paper_id>",
    methods=["POST"]
)
@login_required
def ask_question(paper_id):

    data = request.get_json(
        silent=True
    ) or {}

    question = (
        data.get("question")
        or ""
    ).strip()

    if not question:

        return jsonify({
            "error":
                "Question is required."
        }), 400

    connection = get_connection()

    paper = get_paper_for_user(
        connection,
        paper_id,
        get_current_user_id()
    )

    connection.close()

    if not paper:

        return jsonify({
            "error":
                "Paper not found."
        }), 404

    try:

        summarizer = LocalSummarizer()

        if hasattr(
            summarizer,
            "answer_question"
        ):

            answer = summarizer.answer_question(
                paper["extracted_text"],
                question
            )

        else:

            relevant = find_relevant_sentences(
                paper["extracted_text"],
                question
            )

            if relevant:

                answer = " ".join(
                    relevant
                )

            else:

                answer = (
                    "I could not find relevant information "
                    "in this paper."
                )

        # Prevent the answer from simply repeating the question.
        if answer:

            answer = answer.strip()

            if answer.lower().startswith(
                question.lower()
            ):

                answer = answer[
                    len(question):
                ].lstrip(
                    " :?-–—\n"
                )

        if not answer:

            answer = (
                "I could not find a clear answer "
                "to this question in the paper."
            )

        return jsonify({
            "paper_id":
                paper_id,

            "question":
                question,

            "answer":
                answer
        })

    except Exception as error:

        print(
            "Question answering error:",
            error
        )

        return jsonify({
            "error":
                "Could not answer the question."
        }), 500


# ============================================================
# START READING SESSION
# ============================================================

@app.route(
    "/session/start/<int:paper_id>",
    methods=["POST"]
)
@login_required
def start_session(paper_id):

    user_id = get_current_user_id()

    connection = get_connection()

    paper = get_paper_for_user(
        connection,
        paper_id,
        user_id
    )

    if not paper:

        connection.close()

        return jsonify({
            "error":
                "Paper not found."
        }), 404

    cursor = connection.execute(
        """
        INSERT INTO sessions (
            user_id,
            paper_id
        )
        VALUES (?, ?)
        """,
        (
            user_id,
            paper_id
        )
    )

    connection.commit()

    new_session_id = cursor.lastrowid

    connection.close()

    return jsonify({
        "message":
            "Reading session started.",

        "session_id":
            new_session_id,

        "paper_id":
            paper_id
    }), 201


# ============================================================
# COMPLETE READING SESSION
# ============================================================

@app.route(
    "/session/complete/<int:session_id>",
    methods=["POST"]
)
@login_required
def complete_session(session_id):

    user_id = get_current_user_id()

    connection = get_connection()

    reading_session = get_session_for_user(
        connection,
        session_id,
        user_id
    )

    if not reading_session:

        connection.close()

        return jsonify({
            "error":
                "Reading session not found."
        }), 404

    connection.execute(
        """
        UPDATE sessions
        SET completed_at = CURRENT_TIMESTAMP
        WHERE id = ?
        AND user_id = ?
        """,
        (
            session_id,
            user_id
        )
    )

    connection.commit()

    connection.close()

    return jsonify({
        "message":
            "Reading session completed."
    })


# ============================================================
# SUMMARY
# ============================================================

@app.route(
    "/summarize/<int:paper_id>",
    methods=["POST"]
)
@login_required
def summarize_paper(paper_id):

    user_id = get_current_user_id()

    connection = get_connection()

    paper = get_paper_for_user(
        connection,
        paper_id,
        user_id
    )

    if not paper:

        connection.close()

        return jsonify({
            "error":
                "Paper not found."
        }), 404

    try:

        summarizer = LocalSummarizer()

        summary = summarizer.summarize(
            paper["extracted_text"]
        )

        if not summary:

            connection.close()

            return jsonify({
                "error":
                    "Could not generate summary."
            }), 500

        connection.execute(
            """
            INSERT INTO summaries (
                paper_id,
                summary
            )
            VALUES (?, ?)
            """,
            (
                paper_id,
                summary
            )
        )

        connection.commit()

        connection.close()

        return jsonify({
            "paper_id":
                paper_id,

            "summary":
                summary
        })

    except Exception as error:

        connection.close()

        print(
            "Summary error:",
            error
        )

        return jsonify({
            "error":
                "Could not generate summary."
        }), 500


# ============================================================
# GET SUMMARIES
# ============================================================

@app.route(
    "/summaries/<int:paper_id>",
    methods=["GET"]
)
@login_required
def get_summaries(paper_id):

    user_id = get_current_user_id()

    connection = get_connection()

    paper = get_paper_for_user(
        connection,
        paper_id,
        user_id
    )

    if not paper:

        connection.close()

        return jsonify({
            "error":
                "Paper not found."
        }), 404

    summaries = connection.execute(
        """
        SELECT
            id,
            paper_id,
            summary,
            created_at
        FROM summaries
        WHERE paper_id = ?
        ORDER BY created_at DESC
        """,
        (paper_id,)
    ).fetchall()

    connection.close()

    return jsonify({
        "summaries": [
            dict(summary)
            for summary in summaries
        ]
    })


# ============================================================
# QUIZ QUESTIONS
# ============================================================

def create_quiz_questions(paper_id):
    connection = get_connection()

    paper = connection.execute(
        """
        SELECT extracted_text
        FROM papers
        WHERE id = ?
        """,
        (paper_id,)
    ).fetchone()

    connection.close()

    if not paper:
        return []

    text = paper["extracted_text"]

    sentences = split_into_sentences(text)

    # Keep useful sentences that are long enough to contain
    # meaningful information but not excessively long.
    useful_sentences = []

    for sentence in sentences:

        words = sentence.split()

        if 10 <= len(words) <= 45:
            useful_sentences.append(
                sentence.strip()
            )

    # Remove duplicate sentences while preserving order.
    unique_sentences = []

    seen = set()

    for sentence in useful_sentences:

        key = sentence.lower()

        if key not in seen:
            seen.add(key)
            unique_sentences.append(sentence)

    useful_sentences = unique_sentences

    if len(useful_sentences) < 10:

        return []

    # Select five reasonably different sentences from the paper.
    selected_sentences = []

    step = max(
        1,
        len(useful_sentences) // 10
    )

    index = 0

    while (
        len(selected_sentences) < 5
        and index < len(useful_sentences)
    ):

        sentence = useful_sentences[index]

        if sentence not in selected_sentences:
            selected_sentences.append(sentence)

        index += step

    # If the spacing above did not give us five questions,
    # fill the remaining places from the beginning.
    for sentence in useful_sentences:

        if len(selected_sentences) >= 10:
            break

        if sentence not in selected_sentences:
            selected_sentences.append(sentence)

    selected_sentences = selected_sentences[:10]

    questions = []

    stems = [
    "Which statement is supported by the uploaded paper?",
    "According to the uploaded paper, which statement is correct?",
    "Which of the following reflects information presented in the paper?",
    "What does the uploaded paper state?",
    "Which statement is consistent with the paper?",
    "Which statement is directly supported by the paper?",
    "What information is presented in the uploaded paper?",
    "Which statement accurately reflects the paper?",
    "According to the paper, which statement is true?",
    "Which of the following is stated in the paper?"
    ]

    for index, correct_sentence in enumerate(
        selected_sentences
    ):

        # Choose other sentences from the paper as distractors.
        distractors = []

        for sentence in useful_sentences:

            if sentence == correct_sentence:
                continue

            if sentence in distractors:
                continue

            distractors.append(sentence)

            if len(distractors) == 3:
                break

        if len(distractors) < 3:
            continue

        options = [
            correct_sentence,
            distractors[0],
            distractors[1],
            distractors[2]
        ]


        rotation = index % len(options)

        options = (
            options[rotation:]
            + options[:rotation]
        )

        correct_answer = options.index(
            correct_sentence
        )

        questions.append({
            "id": index + 1,
            "question": stems[index],
            "options": options,
            "correct_answer": correct_answer
        })

    return questions
# ============================================================
# GET QUIZ
# ============================================================

@app.route(
    "/quiz/<int:paper_id>",
    methods=["GET"]
)
@login_required
def get_quiz(paper_id):

    user_id = get_current_user_id()

    connection = get_connection()

    paper = get_paper_for_user(
        connection,
        paper_id,
        user_id
    )

    connection.close()

    if not paper:

        return jsonify({
            "error":
                "Paper not found."
        }), 404

    questions = create_quiz_questions(
        paper_id
    )
    if len(questions) < 10:

        return jsonify({
        "error":
            "The uploaded paper does not contain enough readable content to generate a quiz."
    }), 400

    public_questions = []

    for question in questions:

        public_questions.append({

            "id":
                question["id"],

            "question":
                question["question"],

            "options":
                question["options"]

        })

    return jsonify({
        "paper_id":
            paper_id,

        "questions":
            public_questions
    })

# ============================================================
# SUBMIT QUIZ
# ============================================================

@app.route(
    "/quiz/<int:paper_id>/submit",
    methods=["POST"]
)
@login_required
def submit_quiz(paper_id):

    user_id = get_current_user_id()

    data = request.get_json(
        silent=True
    ) or {}

    answers = data.get("answers")

    submitted_session_id = data.get(
        "session_id"
    )

    if not isinstance(
        answers,
        dict
    ):

        return jsonify({
            "error":
                "Answers must be provided."
        }), 400

    if submitted_session_id is None:

        return jsonify({
            "error":
                "A reading session is required."
        }), 400

    try:

        submitted_session_id = int(
            submitted_session_id
        )

    except (
        TypeError,
        ValueError
    ):

        return jsonify({
            "error":
                "Invalid session ID."
        }), 400

    connection = get_connection()

    # --------------------------------------------------------
    # Verify paper ownership
    # --------------------------------------------------------

    paper = get_paper_for_user(
        connection,
        paper_id,
        user_id
    )

    if not paper:

        connection.close()

        return jsonify({
            "error":
                "Paper not found."
        }), 404

    # --------------------------------------------------------
    # Verify session ownership
    # --------------------------------------------------------

    reading_session = get_session_for_user(
        connection,
        submitted_session_id,
        user_id
    )

    if not reading_session:

        connection.close()

        return jsonify({
            "error":
                "Reading session not found."
        }), 404

    # --------------------------------------------------------
    # Verify session belongs to this paper
    # --------------------------------------------------------

    if (
        reading_session["paper_id"]
        != paper_id
    ):

        connection.close()

        return jsonify({
            "error":
                "The reading session does not belong to this paper."
        }), 400

    # --------------------------------------------------------
    # Prevent submitting after completion
    # --------------------------------------------------------

    if reading_session["completed_at"]:

        connection.close()

        return jsonify({
            "error":
                "This reading session has already been completed."
        }), 400

    # --------------------------------------------------------
    # Get quiz questions
    # --------------------------------------------------------

    questions = create_quiz_questions(
        paper_id
    )

    question_ids = {
        str(question["id"])
        for question in questions
    }

    submitted_ids = set(
        answers.keys()
    )

    if submitted_ids != question_ids:

        connection.close()

        return jsonify({
            "error":
                "Please answer every quiz question."
        }), 400

    # --------------------------------------------------------
    # Validate answers first
    # --------------------------------------------------------

    validated_answers = []

    for question in questions:

        question_id = str(
            question["id"]
        )

        submitted_answer = answers.get(
            question_id
        )

        try:

            submitted_answer = int(
                submitted_answer
            )

        except (
            TypeError,
            ValueError
        ):

            connection.close()

            return jsonify({
                "error":
                    "Invalid quiz answer."
            }), 400

        options = question.get(
            "options",
            []
        )

        if (
            submitted_answer < 0
            or submitted_answer >= len(options)
        ):

            connection.close()

            return jsonify({
                "error":
                    "Invalid quiz answer."
            }), 400

        validated_answers.append({
            "question": question,
            "submitted_answer": submitted_answer,
            "options": options
        })






    # --------------------------------------------------------
    # Quiz answer-key grading and database save
    # --------------------------------------------------------

    total_questions = len(validated_answers)

    if total_questions == 0:
        connection.close()
        return jsonify({
            "error": "No valid quiz answers were submitted."
        }), 400

    existing_result = connection.execute(
        "SELECT id FROM quiz_results WHERE session_id = ?",
        (submitted_session_id,)
    ).fetchone()

    if existing_result:
        connection.close()
        return jsonify({
            "error": "This quiz has already been submitted for this session."
        }), 409

    score = sum(
        1 for item in validated_answers
        if item["submitted_answer"] == item["question"]["correct_answer"]
    )

    connection.execute(
        """
        INSERT INTO quiz_results (
            paper_id, session_id, score, total_questions
        )
        VALUES (?, ?, ?, ?)
        """,
        (paper_id, submitted_session_id, score, total_questions)
    )

    connection.commit()
    connection.close()

    return jsonify({
        "message": "Quiz submitted successfully.",
        "score": score,
        "total_questions": total_questions,
        "percentage": round((score / total_questions) * 100, 1),
        "grading_method": "answer_key",
        "grading_notice": "Your answers were checked against the quiz answer key."
    })
# ============================================================
# HISTORY
# ============================================================

@app.route(
    "/history",
    methods=["GET"]
)
@login_required
def history():

    user_id = get_current_user_id()

    connection = get_connection()

    history_rows = connection.execute(
        """
        SELECT
            s.id AS session_id,
            s.paper_id,
            p.filename,
            s.started_at,
            s.completed_at,
            qr.score,
            qr.total_questions

        FROM sessions s

        INNER JOIN papers p
            ON s.paper_id = p.id

        LEFT JOIN quiz_results qr
            ON qr.session_id = s.id

        WHERE s.user_id = ?

        ORDER BY s.started_at DESC
        """,
        (
            user_id,
        )
    ).fetchall()

    connection.close()

    return jsonify({
        "history": [
            dict(row)
            for row in history_rows
        ]
    })


# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(413)
def request_entity_too_large(error):

    return jsonify({
        "error":
            "File is too large. Maximum size is 20 MB."
    }), 413


@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "error":
            "Resource not found."
    }), 404


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    initialise_database()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
