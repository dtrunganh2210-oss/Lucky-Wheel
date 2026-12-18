import random, sqlite3
from datetime import datetime
from pathlib import Path
from flask import Flask, jsonify, render_template

app = Flask(__name__)
DB_PATH = Path(__file__).resolve().parent / "lucky_wheel.db"
SPIN_COST, START_BALANCE, LOAN_AMOUNT, MAX_DEBT = 50, 500, 100, 500

# Tổng trọng số (weight) = 1 + 5 + 15 + 10 + 5 + 30 + 19 + 10 + 5 = 100%
PRIZES = [
    {"short": "SH 150i",         "label": "JACKPOT: Xe máy SH 150i",  "points": 0,    "weight": 0.5,  "color": "#f59e0b", "gift": True},
    {"short": "+200 điểm",       "label": "+200 điểm",                "points": 200,  "weight": 3,  "color": "#8b5cf6", "gift": False},
    {"short": "+100 điểm",       "label": "+100 điểm",                "points": 100,  "weight": 15, "color": "#3b82f6", "gift": False},
    {"short": "Balo",            "label": "Balo thời trang",          "points": 0,    "weight": 7, "color": "#10b981", "gift": True},
    {"short": "iPhone 18 PM",    "label": "iPhone 18 Pro Max",        "points": 0,    "weight": 5,  "color": "#06b6d4", "gift": True},
    {"short": "May mắn lần sau", "label": "Chúc bạn may mắn lần sau", "points": 0,    "weight": 25, "color": "#64748b", "gift": False},
    {"short": "-50 điểm",        "label": "Trừ 50 điểm",              "points": -50,  "weight": 19, "color": "#ef4444", "gift": False},
    {"short": "+150 điểm",       "label": "+150 điểm",                "points": 150,  "weight": 10, "color": "#ec4899", "gift": False},
    {"short": "-100 điểm",       "label": "Trừ 100 điểm",             "points": -100, "weight": 15.5,  "color": "#991b1b", "gift": False},
]

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS player (id INTEGER PRIMARY KEY CHECK (id=1), balance INTEGER, debt INTEGER)")
        conn.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY AUTOINCREMENT, prize TEXT, net_change INTEGER, balance_after INTEGER, created_at TEXT)")
        conn.execute("INSERT OR IGNORE INTO player (id, balance, debt) VALUES (1, ?, 0)", (START_BALANCE,))

def load_state(conn):
    p = conn.execute("SELECT balance, debt FROM player WHERE id = 1").fetchone()
    rows = conn.execute("SELECT prize, net_change, balance_after, created_at FROM history ORDER BY id DESC LIMIT 10").fetchall()
    return {"balance": p["balance"], "debt": p["debt"], "history": [dict(r) for r in rows]}

@app.route("/")
def home():
    return render_template("index.html", prizes=PRIZES, spin_cost=SPIN_COST, max_debt=MAX_DEBT)

@app.route("/api/state")
def api_state():
    with get_conn() as conn:
        return jsonify(load_state(conn))

@app.route("/api/spin", methods=["POST"])
def api_spin():
    with get_conn() as conn:
        p = conn.execute("SELECT balance, debt FROM player WHERE id = 1").fetchone()
        if p["debt"] > MAX_DEBT:
            return jsonify({"error": f"Bạn đã nợ quá {MAX_DEBT} điểm nên không thể quay nữa!"}), 400
        if p["balance"] < SPIN_COST:
            if p["debt"] + LOAN_AMOUNT > MAX_DEBT:
                return jsonify({"error": f"Hết điểm và đã chạm hạn mức nợ tối đa ({MAX_DEBT}đ)! Không thể quay tiếp."}), 400
            return jsonify({"error": "Hết điểm! Bạn bắt buộc phải bấm Mượn +100đ để tiếp tục."}), 400
        idx = random.choices(range(len(PRIZES)), weights=[x["weight"] for x in PRIZES], k=1)[0]
        prize = PRIZES[idx]
        new_bal = max(0, p["balance"] - SPIN_COST + prize["points"])
        net = new_bal - p["balance"]
        now = datetime.now().strftime("%H:%M:%S %d/%m")
        conn.execute("UPDATE player SET balance = ? WHERE id = 1", (new_bal,))
        conn.execute("INSERT INTO history (prize, net_change, balance_after, created_at) VALUES (?, ?, ?, ?)", (prize["label"], net, new_bal, now))
        state = load_state(conn)
        state.update({"index": idx, "prize": prize["label"], "net_change": net, "gift": prize["gift"]})
        return jsonify(state)

@app.route("/api/borrow", methods=["POST"])
def api_borrow():
    with get_conn() as conn:
        p = conn.execute("SELECT balance, debt FROM player WHERE id = 1").fetchone()
        if p["balance"] >= SPIN_COST:
            return jsonify({"error": "Bạn vẫn còn đủ điểm để quay!"}), 400
        if p["debt"] + LOAN_AMOUNT > MAX_DEBT:
            return jsonify({"error": f"Không thể mượn thêm vì sẽ nợ quá {MAX_DEBT} điểm!"}), 400
        new_bal, new_debt = p["balance"] + LOAN_AMOUNT, p["debt"] + LOAN_AMOUNT
        now = datetime.now().strftime("%H:%M:%S %d/%m")
        conn.execute("UPDATE player SET balance = ?, debt = ? WHERE id = 1", (new_bal, new_debt))
        conn.execute("INSERT INTO history (prize, net_change, balance_after, created_at) VALUES (?, ?, ?, ?)", ("Mượn điểm khẩn cấp", LOAN_AMOUNT, new_bal, now))
        return jsonify(load_state(conn))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)