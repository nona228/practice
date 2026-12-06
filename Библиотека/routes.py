from datetime import date
import sqlite3
from flask import render_template, request, redirect, url_for, flash
from database import get_db, get_books
from services import get_stats, calculate_due_date, calculate_fine


def register_routes(app):
    @app.route("/")
    def home():
        stats = get_stats()
        with get_db() as db:
            recent = db.execute("""
                SELECT i.reader, b.name AS book, i.issue_date, i.due_date
                FROM issues i JOIN books b ON b.id = i.book_id
                ORDER BY i.id DESC LIMIT 5
            """).fetchall()
        return render_template("home.html", stats=stats, recent=recent, active="home")

    @app.route("/books")
    def books_page():
        return render_template("books.html", books=get_books(), active="books")

    @app.route("/issue", methods=["GET", "POST"])
    def issue_page():
        books = get_books()
        if request.method == "POST":
            book_id = request.form.get("book_id", type=int)
            reader = request.form.get("reader", "").strip()
            book = next((item for item in books if item["id"] == book_id), None)
            if not reader:
                flash("Введите имя читателя.", "error")
            elif not book:
                flash("Выберите книгу из списка.", "error")
            elif book["free"] <= 0:
                flash("Свободных экземпляров этой книги нет.", "error")
            else:
                today = date.today()
                due = calculate_due_date(today)
                try:
                    with get_db() as db:
                        db.execute("""
                            INSERT INTO issues (book_id, reader, issue_date, due_date)
                            VALUES (?, ?, ?, ?)
                        """, (book_id, reader, str(today), str(due)))
                    flash(f"Книга «{book['name']}» выдана читателю {reader}. Вернуть до {due}.", "success")
                    return redirect(url_for("issue_page"))
                except sqlite3.Error:
                    flash("Не удалось сохранить выдачу. Проверьте базу данных.", "error")
        return render_template("issue.html", books=books, active="issue")

    @app.route("/returns", methods=["GET", "POST"])
    def returns_page():
        if request.method == "POST":
            issue_id = request.form.get("issue_id", type=int)
            with get_db() as db:
                item = db.execute("""
                    SELECT i.reader, i.due_date, b.name AS book
                    FROM issues i JOIN books b ON b.id = i.book_id
                    WHERE i.id = ? AND i.return_date IS NULL
                """, (issue_id,)).fetchone()
                if item:
                    today = date.today()
                    fine = calculate_fine(date.fromisoformat(item["due_date"]), today)
                    db.execute(
                        "UPDATE issues SET return_date = ?, fine = ? WHERE id = ?",
                        (str(today), fine, issue_id),
                    )
                    flash(f"Книга «{item['book']}» возвращена читателем {item['reader']}. Штраф: {fine} руб.", "success")
                else:
                    flash("Не удалось найти активную выдачу.", "error")
            return redirect(url_for("returns_page"))

        with get_db() as db:
            issues = db.execute("""
                SELECT i.id, i.reader, b.name AS book, i.issue_date, i.due_date
                FROM issues i JOIN books b ON b.id = i.book_id
                WHERE i.return_date IS NULL ORDER BY i.due_date
            """).fetchall()
        return render_template("returns.html", issues=issues, today=str(date.today()), active="returns")

    @app.route("/debtors")
    def debtors_page():
        with get_db() as db:
            debtors = db.execute("""
                SELECT i.reader, b.name AS book, i.due_date
                FROM issues i JOIN books b ON b.id = i.book_id
                WHERE i.return_date IS NULL AND i.due_date < ?
                ORDER BY i.due_date
            """, (str(date.today()),)).fetchall()
        return render_template("debtors.html", debtors=debtors, active="debtors")

    @app.route("/popularity")
    def popularity_page():
        with get_db() as db:
            popular = db.execute("""
                SELECT b.name, b.author, COUNT(i.id) AS amount
                FROM books b LEFT JOIN issues i ON b.id = i.book_id
                GROUP BY b.id ORDER BY amount DESC, b.name
            """).fetchall()
        return render_template("popularity.html", popular=popular, active="popularity")

    @app.route("/statistics")
    def statistics_page():
        return render_template("statistics.html", stats=get_stats(), active="statistics")

    @app.route("/report")
    def report_page():
        return render_template("report.html", stats=get_stats(), active="report")
