from datetime import date
from flask import Flask
from config import SECRET_KEY
from database import init_db
from routes import register_routes


def create_app():
    app = Flask(__name__)
    app.secret_key = SECRET_KEY
    register_routes(app)

    @app.context_processor
    def inject_date():
        return {"current_date": date.today().strftime("%d.%m.%Y")}

    return app


app = create_app()

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
