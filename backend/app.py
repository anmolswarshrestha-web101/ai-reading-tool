from flask import Flask, request
from flask_cors import CORS
import fitz  # PyMuPDF

app = Flask(__name__)
CORS(app)
from flask import F lask, request
from flask_cors import CORS
import fitz  # PyMuPDF

app = Flask(__name__)
CORS(app)  # allows the React frontend (different port) to call this API

# 👇 paste the database code HERE, right below CORS(app)
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
db = SQLAlchemy(app)


class Paper(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    abstract = db.Column(db.Text, nullable=True)
    uploaded_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"<Paper {self.title}>"


@app.route("/health")
def health():
    """Confirms the server is running."""
    return {"status": "ok"}


@app.route("/upload", methods=["POST"])
def upload():
    """Accepts a PDF file and returns its extracted text."""
    if "file" not in request.files:
        return {"error": "No file provided"}, 400

    uploaded_file = request.files["file"]
    document = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    extracted_text = "\n".join(page.get_text() for page in document)

    return {"text": extracted_text}


if __name__ == "__main__":
    app.run(debug=True, port=5000)