"""
Entry point to run the Clinic System locally.

Usage:
    python run.py

Opens at:
    http://127.0.0.1:5000
Swagger API Docs:
    http://127.0.0.1:5000/apidocs
"""

from app import create_app

app = create_app()

if __name__ == "__main__":
    print("Clinic System running at http://127.0.0.1:5000")
    print("Swagger API docs available at http://127.0.0.1:5000/apidocs")
    app.run(host="127.0.0.1", port=5000, debug=True)
