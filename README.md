
# 🎉 EventHub — Campus Event Management System

A full-stack web application for discovering, registering, and managing campus events.

---

## 🚀 Features

- 🔐 User Signup & Login with session management
- 🗓️ Browse & filter events by category
- 📝 Event registration with certificate generation
- 👤 Admin/Organizer panel with full CRUD access
- 📬 Contact form with message storage
- 📅 Event calendar view

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| Database | MySQL |
| Frontend | HTML, CSS, JavaScript |
| Deployment | Railway |

---

## ⚙️ Setup Locally

### 1. Clone the repo
```bash
git clone https://github.com/YOURUSERNAME/eventhub.git
cd eventhub
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Setup MySQL database
- Create a database named `eventhubdb`
- Run the SQL schema from `schema.sql`

### 4. Update database credentials in `app.py`
```python
def get_connection():
    con = mysql.connector.connect(
        host='127.0.0.1',
        user='root',
        password='YOUR_PASSWORD',
        database='eventhubdb'
    )
    return con
```

### 5. Run the app
```bash
python app.py
```
Visit `http://localhost:5000`

---

## 🔑 Admin Panel

Access the organizer/admin panel at `/organizer`

| Field | Value |
|-------|-------|
| Email | demo@gmail.com |
| Password | demo |

---

## 📁 Project Structure

```
EventHub/
├── app.py              # Main Flask application
├── forms.py            # WTForms definitions
├── Procfile            # Railway/Gunicorn config
├── requirements.txt    # Python dependencies
├── templates/          # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── signup.html
│   ├── events.html
│   ├── organizer.html
│   └── ...
└── static/
    ├── images/
    └── css/
```

---

## 🌐 Live Demo

[https://eventhub-production.up.railway.app](https://eventhub-production.up.railway.app)

---

## 👨‍💻 Developer

Made with ❤️ for college event management.
