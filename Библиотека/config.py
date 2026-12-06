import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("LIBRARY_DB_PATH", os.path.join(BASE_DIR, "library.db"))
SECRET_KEY = os.environ.get("LIBRARY_SECRET_KEY", "library-local-secret")
FINE_PER_DAY = 10
LOAN_DAYS = 14
