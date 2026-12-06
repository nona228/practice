
from datetime import date, timedelta
from database import get_db
from config import FINE_PER_DAY, LOAN_DAYS


def calculate_due_date(issue_date=None):
    issue_date = issue_date or date.today()
    return issue_date + timedelta(days=LOAN_DAYS)


def calculate_fine(due_date, return_date=None):
    return_date = return_date or date.today()
    late_days = max(0, (return_date - due_date).days)
    return late_days * FINE_PER_DAY


def get_stats():
    with get_db() as db:
        books = db.execute(
            "SELECT COUNT(*), COALESCE(SUM(total), 0) FROM books"
        ).fetchone()
        issued = db.execute(
            "SELECT COUNT(*) FROM issues WHERE return_date IS NULL"
        ).fetchone()[0]
        overdue = db.execute(
            "SELECT COUNT(*) FROM issues WHERE return_date IS NULL AND due_date < ?",
            (str(date.today()),),
        ).fetchone()[0]
        total_issues = db.execute("SELECT COUNT(*) FROM issues").fetchone()[0]
    copies = books[1]
    
    return {
        "titles": books[0],
        "copies": copies,
        "issued": issued,
        "free": copies - issued,
        "overdue": overdue,
        "total_issues": total_issues,
        "turnover": total_issues / copies if copies else 0,
    }
