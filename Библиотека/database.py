import sqlite3
from config import DB_PATH


def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                author TEXT NOT NULL,
                total INTEGER NOT NULL CHECK(total >= 0)
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS issues (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                reader TEXT NOT NULL,
                issue_date TEXT NOT NULL,
                due_date TEXT NOT NULL,
                return_date TEXT,
                fine INTEGER DEFAULT 0,
                FOREIGN KEY (book_id) REFERENCES books(id)
            )
        """)
        count = db.execute("SELECT COUNT(*) FROM books").fetchone()[0]
        if count == 0:
            db.executemany(
                "INSERT INTO books (name, author, total) VALUES (?, ?, ?)",
                [
                    ("Война и мир", "Лев Толстой", 5),
                    ("Преступление и наказание", "Фёдор Достоевский", 4),
                    ("Мастер и Маргарита", "Михаил Булгаков", 3),
                    ("Евгений Онегин", "Александр Пушкин", 4),
                    ("Отцы и дети", "Иван Тургенев", 3),
                ],
            )


def get_books():
    with get_db() as db:
        return db.execute("""
            SELECT b.id, b.name, b.author, b.total,
                b.total - (
                    SELECT COUNT(*) FROM issues i
                    WHERE i.book_id = b.id AND i.return_date IS NULL
                ) AS free
            FROM books b ORDER BY b.name
        """).fetchall()
