from flask import Flask, render_template
import requests, sqlite3
from datetime import datetime

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('quotes.db')
    conn.execute('CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, text TEXT UNIQUE, author TEXT, fetched_at TEXT)')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    new_quote = None
    error = None
    try:
        res = requests.get('https://dummyjson.com/quotes/random', timeout=5)
        data = res.json()
        new_quote = {'text': data['quote'], 'author': data['author']}
        conn = sqlite3.connect('quotes.db')
        try:
            conn.execute("INSERT INTO history (text, author, fetched_at) VALUES (?, ?, ?)", (new_quote['text'], new_quote['author'], datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        conn.close()
    except Exception:
        error = "Quote ni teesukoradam lo problem vachindi. Malli try cheyyandi!"
    conn = sqlite3.connect('quotes.db')
    history = conn.execute("SELECT text, author, fetched_at FROM history ORDER BY id DESC LIMIT 10").fetchall()
    conn.close()
    return render_template('index.html', quote=new_quote, history=history, error=error)

if __name__ == '__main__':
    app.run(debug=True)
