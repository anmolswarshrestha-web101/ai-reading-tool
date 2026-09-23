from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import fitz
import os

from database import get_connection, initialise_database


app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def extract_text_from_pdf(file_path):
    document = fitz.open(file_path)

    text = ""

    for page in document:
        text += page.get_text()

    document.close()

    return text


@app.route("/")
def home():
    return jsonify({
        "message": "AI-Assisted Academic Reading Tool backend is running."
    })


@app.route("/upload", methods=["POST"])
def upload_pdf():

    if "file" not in request.files:
        return jsonify({
            "error": "No file was uploaded."
        }), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({
            "error": "No file was selected."
        }), 400

    if not allowed_file(file.filename):
        return jsonify({
            "error": "Only PDF files are supported."
        }), 400

    filename = secure_filename(file.filename)

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    file.save(file_path)

    try:
        extracted_text = extract_text_from_pdf(file_path)
    except Exception as error:
        return jsonify({
            "error": f"Could not extract PDF text: {str(error)}"
        }), 500

    if not extracted_text.strip():
        return jsonify({
            "error": "No readable text was found in this PDF."
        }), 400

    connection = get_connection()

    cursor = connection.execute(
        """
        INSERT INTO papers (filename, extracted_text)
        VALUES (?, ?)
        """,
        (filename, extracted_text)
    )

    paper_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return jsonify({
        "message": "PDF uploaded and text extracted successfully.",
        "paper_id": paper_id,
        "filename": filename,
        "text": extracted_text
    })


if __name__ == "__main__":
    initialise_database()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )