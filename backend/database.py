import sqlite3


DATABASE = "reading_tool.db"


def get_connection():

    connection = sqlite3.connect(DATABASE)

    connection.row_factory = sqlite3.Row

    return connection


def initialise_database():

    connection = get_connection()

    # ==========================================
    # USERS
    # ==========================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT NOT NULL UNIQUE,

            password TEXT NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)


    # ==========================================
    # PAPERS / DOCUMENTS
    # ==========================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS papers (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            filename TEXT NOT NULL,

            extracted_text TEXT NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)


    # ==========================================
    # SUMMARIES
    # ==========================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS summaries (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            paper_id INTEGER NOT NULL,

            summary TEXT NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (paper_id)
                REFERENCES papers(id)

        )
    """)


    # ==========================================
    # SESSIONS
    # ==========================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS sessions (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER,

            paper_id INTEGER NOT NULL,

            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            completed_at TIMESTAMP,

            FOREIGN KEY (user_id)
                REFERENCES users(id),

            FOREIGN KEY (paper_id)
                REFERENCES papers(id)

        )
    """)


    # ==========================================
    # QUIZ RESULTS
    # ==========================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            paper_id INTEGER NOT NULL,

            session_id INTEGER,

            score INTEGER NOT NULL,

            total_questions INTEGER NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (paper_id)
                REFERENCES papers(id),

            FOREIGN KEY (session_id)
                REFERENCES sessions(id)

        )
    """)


    connection.commit()

    connection.close()