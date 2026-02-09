from flask import Flask, render_template, request, redirect, session, abort
import json, hashlib, os, time
from functools import wraps

app = Flask(__name__)
app.secret_key = "secret123"
DATA_FILE = "blockchain.json"

# =========================
# BLOCK
# =========================
class Block:
    def __init__(self, index, data, prev_hash):
        self.index = index
        self.timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        self.data = data
        self.prev_hash = prev_hash
        self.hash = self.calc_hash()

    def calc_hash(self):
        raw = f"{self.index}{self.timestamp}{self.data}{self.prev_hash}"
        return hashlib.sha256(raw.encode()).hexdigest()

# =========================
# BLOCKCHAIN
# =========================
class Blockchain:
    def __init__(self):
        self.chain = []
        self.load()

    def create_genesis(self):
        self.chain = [Block(0, "GENESIS", "0")]
        self.save()

    def add_block(self, data):
        last = self.chain[-1]
        self.chain.append(Block(len(self.chain), data, last.hash))
        self.save()

    def save(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([b.__dict__ for b in self.chain], f, indent=4, ensure_ascii=False)

    def load(self):
        if not os.path.exists(DATA_FILE):
            self.create_genesis()
            return

        try:
            with open(DATA_FILE, encoding="utf-8") as f:
                data = json.load(f)

            self.chain = []
            for b in data:
                block = Block(b["index"], b["data"], b["prev_hash"])
                block.timestamp = b["timestamp"]
                block.hash = b["hash"]
                self.chain.append(block)

        except:
            self.create_genesis()

blockchain = Blockchain()

# =========================
# AUTH
# =========================
def login_required(role=None):
    def wrapper(fn):
        @wraps(fn)
        def inner(*args, **kwargs):
            if "user" not in session:
                return redirect("/login")
            if role and session.get("role") != role:
                abort(403)
            return fn(*args, **kwargs)
        return inner
    return wrapper

# =========================
# ROUTES
# =========================
@app.route("/")
def home():
    if "role" in session:
        return redirect("/teacher" if session["role"] == "teacher" else "/student")
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        if u == "teacher" and p == "123":
            session["user"] = u
            session["role"] = "teacher"
            return redirect("/teacher")

        if u == "student" and p == "123":
            session["user"] = u
            session["role"] = "student"
            return redirect("/student")

        return render_template("login.html", error="Sai tài khoản")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/teacher")
@login_required("teacher")
def teacher():
    return render_template("manage.html", chain=blockchain.chain)

@app.route("/student")
@login_required("student")
def student():
    return render_template("student.html")

@app.route("/add", methods=["POST"])
@login_required("teacher")
def add():
    blockchain.add_block({
        "student_id": request.form["student_id"],
        "subject": request.form["subject"],
        "score": request.form["score"]
    })
    return redirect("/teacher")

@app.route("/verify", methods=["GET", "POST"])
@login_required()
def verify():
    result = None
    if request.method == "POST":
        sid = request.form["student_id"]
        subject = request.form["subject"]

        for b in blockchain.chain:
            if isinstance(b.data, dict):
                if b.data.get("student_id") == sid and b.data.get("subject") == subject:
                    result = {"status": "HỢP LỆ", "block": b.index, "hash": b.hash}
                    break
        if not result:
            result = {"status": "KHÔNG TỒN TẠI"}

    return render_template("verify.html", result=result)

@app.route("/explorer")
@login_required()
def explorer():
    return render_template("explorer.html", blocks=blockchain.chain)

# =========================
# RUN
# =========================
@app.route("/lookup", methods=["GET", "POST"])
@login_required("student")
def lookup():
    result = None

    if request.method == "POST":
        student_id = request.form["student_id"]

        for block in blockchain.chain:
            if isinstance(block.data, dict):
                if block.data.get("student_id") == student_id:
                    result = block.data
                    break

    return render_template("lookup.html", result=result)

if __name__ == "__main__":
    app.run()

