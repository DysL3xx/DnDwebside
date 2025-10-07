from flask import Flask, request, render_template, g
import sqlite3
import os

app = Flask(__name__)
DB = os.path.join(os.path.dirname(__file__), "db", "DNDudes.db")  # ✅ points to ./db/DNDudes.db

def get_db_characters():
    if 'db' not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

# === ROUTES ===

@app.route("/", methods=["GET"])
def home_page():
    return render_template("home.html", title="Home")

@app.route("/search", methods=["GET", "POST"])
def search_page():
    members = []
    if request.method == "POST":
        search_term = request.form.get("search_term", "")
        members = db_search(search_term)
    
    return render_template("search.html", title="Character Search", members=members)

@app.route("/docs", methods=["GET"])
def docs_page():
    return render_template("docs.html", title="Documentation")

# === SEARCH FUNCTION ===

def db_search(search_term):
    db = get_db_characters()

    query = """
        SELECT *
        FROM PCNPCCharecters
        WHERE Charecters_Name LIKE ?
           OR Charecters_Class LIKE ?
           OR Charecters_Level LIKE ?
    """
    params = [f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"]

    cur = db.execute(query, params)
    data = cur.fetchall()

    if data:
        print("DEBUG row keys:", data[0].keys())  # <-- will show exact column names

    return [dict(row) for row in data]


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
