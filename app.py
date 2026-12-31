"""Portfolio of Dibyaranjan Guin - Flask app. Edit PROFILE/PROJECTS to update the site."""
import os, re, sqlite3, json, urllib.request
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify

load_dotenv()
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
DB = os.path.join(app.root_path, "messages.db")

PROFILE = {
    "name": "Dibyaranjan Guin",
    "role": "Full-stack and software developer",
    "intro": "MCA student at GIET University, Gunupur. I build web applications end to end, from database to interface.",
    "email": "iradibya@gmail.com",
    "phone": "9668041535",
    "github": "https://github.com/Coder-Dibya",
    "linkedin": "https://www.linkedin.com/in/dibyaranjan-guin",
    "resume": "https://drive.google.com/file/d/1vOz5fqQvvk3jhU6UbQenn9ZuwQDbv1Tf/view?usp=drive_link",
}
PROJECTS = [
    {"name": "SENTRY", "tag": "python",
     "repo": "https://github.com/Coder-Dibya",  # TODO: paste this project's repository link
     "title": "Hybrid ML monitoring for silent failures",
     "points": ["Monitors five ML models (healthcare, loans, fraud, cybersecurity, machine failure) with CSV upload, risk scores, alerts, charts and downloadable reports.",
                "Hybrid risk score combines data-quality rules, statistical drift tests and Isolation Forest: 0.989 AUC separating simulated faulty data from clean data across five datasets."],
     "stack": ["Python", "FastAPI", "scikit-learn", "Java", "Spring Boot", "MySQL", "JavaScript"]},
    {"name": "ShopSphere", "tag": "php",
     "repo": "https://github.com/Coder-Dibya",  # TODO: paste this project's repository link
     "title": "Full-stack e-commerce web application",
     "points": ["User authentication, product management, shopping cart and checkout.",
                "Database-driven operations with Razorpay payment integration in test mode."],
     "stack": ["PHP", "MySQL", "HTML", "CSS", "JavaScript", "Razorpay"]},
]
SKILLS = {
    "Languages": "Python, Java, JavaScript, C, PHP",
    "Frontend": "HTML5, CSS3, Angular, Bootstrap, jQuery",
    "Backend": "FastAPI, Django, Spring Boot, Node.js, Express.js",
    "Data and ML": "MySQL, MongoDB, Oracle, scikit-learn, Pandas, TensorFlow",
    "Tools": "Git, GitHub, Postman",
}
JOURNEY = [
    ("June 2026", "Full stack developer intern, PCS Global", "Built a real-time chat app with React, Node, Express, MongoDB and Socket.IO."),
    ("April to June 2026", "Python full stack intern, EduSkills", "Worked on full-stack development with Django."),
    ("2025 to 2027", "MCA, GIET University", "Currently pursuing."),
    ("2025", "B.Sc. Computer Science (Hons), Utkal University", "Completed."),
]

def db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, name TEXT, email TEXT, body TEXT, sent TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    return con

def send_email(name, email, body):
    """Email the message to you through the Resend HTTPS API. Returns True on success."""
    key = os.getenv("RESEND_API_KEY")
    if not key:
        app.logger.error("RESEND_API_KEY is not set; no email sent")
        return False
    data = {"from": "Portfolio <onboarding@resend.dev>",
            "to": [os.getenv("MAIL_TO", PROFILE["email"])],
            "reply_to": email, "subject": "New portfolio message",
            "text": f"Name: {name}\nEmail: {email}\n\n{body}"}
    req = urllib.request.Request("https://api.resend.com/emails", json.dumps(data).encode(),
          {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "portfolio/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=10):
            return True
    except OSError as err:
        app.logger.error("Email failed: %s", err)
        return False

@app.get("/")
def home():
    return render_template("index.html", p=PROFILE, projects=PROJECTS, skills=SKILLS, journey=JOURNEY)

@app.post("/api/contact")
def contact():
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        return jsonify(ok=False, message="Invalid request."), 400
    name, email, body = (str(d.get(k, "")).strip() for k in ("name", "email", "message"))
    if not (0 < len(name) <= 80 and len(email) <= 120 and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) and 10 <= len(body) <= 2000):
        return jsonify(ok=False, message="Enter your name, a valid email and at least 10 characters."), 400
    con = db()
    with con:
        con.execute("INSERT INTO messages(name,email,body) VALUES(?,?,?)", (name, email, body))
    con.close()
    if send_email(name, email, body):
        return jsonify(ok=True, message="Message sent. Thank you.")
    return jsonify(ok=False, message=f"Email delivery failed. Please write to {PROFILE['email']}."), 502

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
