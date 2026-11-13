import os
import sqlite3


# ============================================================
# DATABASE LOCATION
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

DATABASE = os.path.join(
    BASE_DIR,
    "reading_tool.db"
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    connection = sqlite3.connect(
        DATABASE
    )

    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# ADD COLUMN IF MISSING
# ============================================================

def add_column_if_missing(
    connection,
    table_name,
    column_name,
    column_definition
):

    columns = connection.execute(
        f"PRAGMA table_info({table_name})"
    ).fetchall()

    column_names = [
        column["name"]
        for column in columns
    ]

    if column_name not in column_names:

        print(
            f"Adding {column_name} "
            f"to {table_name}..."
        )

        connection.execute(
            f"""
            ALTER TABLE {table_name}
            ADD COLUMN {column_name}
            {column_definition}
            """
        )


# ============================================================
# INITIALISE DATABASE
# ============================================================

def initialise_database():

    print(
        f"Using database: {DATABASE}"
    )

    connection = get_connection()

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    # ========================================================
    # USERS
    # ========================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT NOT NULL UNIQUE,

            password TEXT NOT NULL,

            created_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP

        )
    """)

    # ========================================================
    # PAPERS
    # ========================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS papers (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER,

            filename TEXT NOT NULL,

            extracted_text TEXT NOT NULL,

            created_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP

        )
    """)

    add_column_if_missing(
        connection,
        "papers",
        "user_id",
        "INTEGER"
    )

    # ========================================================
    # SUMMARIES
    # ========================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS summaries (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            paper_id INTEGER NOT NULL,

            summary TEXT NOT NULL,

            created_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP

        )
    """)

    # ========================================================
    # SESSIONS
    # ========================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS sessions (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER,

            paper_id INTEGER NOT NULL,

            started_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP,

            completed_at TIMESTAMP

        )
    """)

    add_column_if_missing(
        connection,
        "sessions",
        "user_id",
        "INTEGER"
    )

    add_column_if_missing(
        connection,
        "sessions",
        "completed_at",
        "TIMESTAMP"
    )

    # ========================================================
    # QUIZ RESULTS
    # ========================================================

    connection.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            paper_id INTEGER NOT NULL,

            session_id INTEGER,

            score INTEGER NOT NULL,

            total_questions INTEGER NOT NULL,

            created_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP

        )
    """)

    # ========================================================
    # IMPORTANT DATABASE MIGRATION
    # ========================================================

    add_column_if_missing(
        connection,
        "quiz_results",
        "session_id",
        "INTEGER"
    )

    add_column_if_missing(
        connection,
        "quiz_results",
        "total_questions",
        "INTEGER DEFAULT 0"
    )

    # ========================================================
    # COMMIT
    # ========================================================

    connection.commit()

    # ========================================================
    # SHOW DATABASE STRUCTURE
    # ========================================================

    quiz_columns = connection.execute(
        "PRAGMA table_info(quiz_results)"
    ).fetchall()

    print(
        "\nquiz_results columns:"
    )

    for column in quiz_columns:

        print(
            f"  - {column['name']}"
        )

    connection.close()

    print(
        "\nDatabase initialisation complete."
    )


# ============================================================
# RUN DIRECTLY
# ============================================================

if __name__ == "__main__":

    initialise_database()