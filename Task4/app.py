from flask import Flask, render_template
import requests
import sqlite3

app = Flask(__name__)

# Create database and table
def init_db():
    conn = sqlite3.connect("quotes.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quote TEXT,
        author TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


@app.route('/')
def home():

    try:
        # Fetch random quote
        response = requests.get(
            "https://dummyjson.com/quotes/random",
            timeout=5
        )

        data = response.json()

        quote = data["quote"]
        author = data["author"]

        # Save quote to database
        conn = sqlite3.connect("quotes.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO history (quote, author) VALUES (?, ?)",
            (quote, author)
        )

        conn.commit()

        # Fetch last 10 quotes
        cursor.execute("""
        SELECT quote, author
        FROM history
        ORDER BY id DESC
        LIMIT 10
        """)

        history = cursor.fetchall()

        conn.close()

    except Exception as e:
        quote = "Unable to fetch quote."
        author = "System"
        history = []
        print("Error:", e)

    return render_template(
        "index.html",
        quote=quote,
        author=author,
        history=history
    )


if __name__ == "__main__":
    app.run(debug=True)