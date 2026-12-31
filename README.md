# Dibyaranjan Guin - Portfolio
Flask, SQLite, HTML, CSS and JavaScript. Responsive, light/dark theme, project filter, drift demo, contact form.

## Run
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000

## Email setup
1. Sign up at resend.com with iradibya@gmail.com and create an API key.
2. Copy `.env.example` to `.env`, paste the key, restart the app.
3. When deploying, add RESEND_API_KEY in the host's environment variables.

## Deploy (e.g. Render)
Build: `pip install -r requirements.txt`  Start: `gunicorn app:app`

Messages are stored in `messages.db`. Hosts with temporary disks erase it on restart.
