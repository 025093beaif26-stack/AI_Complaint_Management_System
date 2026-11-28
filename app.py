from flask import Flask, render_template, request, redirect, session
import joblib
import sqlite3
import os
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY')

# Load AI models
category_model = joblib.load('complaint_model.pkl')
sentiment_model = joblib.load('sentiment_model.pkl')
urgency_model = joblib.load('urgency_model.pkl')


# Create database
def create_database():
    conn = sqlite3.connect('complaints.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            complaint TEXT,
            category TEXT,
            sentiment TEXT,
            urgency TEXT,
            status TEXT DEFAULT 'Pending'
        )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS complaint_status_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        complaint_id INTEGER NOT NULL,
        status TEXT NOT NULL,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        note TEXT,
        FOREIGN KEY (complaint_id) REFERENCES complaints(id)
    )
''')

    conn.commit()
    conn.close()


create_database()


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/submit', methods=['GET'])
def submit_form():
    return render_template('submit_complaint.html')
@app.route('/submit', methods=['POST'])
def submit():

    name = request.form['name']
    email = request.form['email']
    complaint = request.form['complaint']

    category = category_model.predict([complaint])[0]
    sentiment = sentiment_model.predict([complaint])[0]
    urgency = urgency_model.predict([complaint])[0]

    conn = sqlite3.connect('complaints.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO complaints
        (name, email, complaint, category, sentiment, urgency)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (name, email, complaint, category, sentiment, urgency))
    complaint_id = cursor.lastrowid  
    cursor.execute(
    "INSERT INTO complaint_status_history (complaint_id, status, note) VALUES (?, ?, ?)",
    (complaint_id, 'Pending', 'Complaint submitted')
)
    conn.commit()
    conn.close()

    return render_template(
        'result.html',
        category=category,
        sentiment=sentiment,
        urgency=urgency,
        status='Pending',
        complaint_id=complaint_id
    )
@app.route('/track', methods=['GET', 'POST'])
def track():
    complaint = None
    history = []
    searched = False

    if request.method == 'POST':
        searched = True
        complaint_id = request.form.get('complaint_id', '').strip()

        if complaint_id.isdigit():
            conn = sqlite3.connect('complaints.db')
            cursor = conn.cursor()

            cursor.execute(
                'SELECT id, category, sentiment, urgency, status '
                'FROM complaints WHERE id = ?',
                (int(complaint_id),)
            )
            complaint = cursor.fetchone()

            if complaint:
                cursor.execute(
                    'SELECT status, updated_at, note '
                    'FROM complaint_status_history '
                    'WHERE complaint_id = ? ORDER BY id',
                    (int(complaint_id),)
                )
                history = cursor.fetchall()

            conn.close()

    return render_template(
        'track_complaint.html',
        complaint=complaint,
        searched=searched,
        history=history
    )


@app.route('/admin')
def admin():
    if not session.get('is_admin'):
        return redirect('/admin/login')

    conn = sqlite3.connect('complaints.db')
    cursor = conn.cursor()

    search = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()
    urgency_filter = request.args.get('urgency', '').strip()

    query = 'SELECT * FROM complaints WHERE 1=1'
    params = []

    if search:
        term = f'%{search}%'
        query += (
            ' AND (CAST(id AS TEXT) LIKE ? '
            'OR name LIKE ? OR complaint LIKE ?)'
        )
        params.extend([term, term, term])

    if status_filter:
        query += ' AND status = ?'
        params.append(status_filter)

    if urgency_filter:
        query += ' AND urgency = ?'
        params.append(urgency_filter)

    query += ' ORDER BY id DESC'
    cursor.execute(query, params)
    complaints = cursor.fetchall()
    conn.close()

    return render_template(
        'admin.html',
        complaints=complaints,
        search=search,
        status_filter=status_filter,
        urgency_filter=urgency_filter
    )
          return render_template(
        'admin.html',
        complaints=complaints,
        search=search,
        status_filter=status_filter,
        urgency_filter=urgency_filter
    )
@app.route('/update_status/<int:complaint_id>', methods=['POST'])
def update_status(complaint_id):
    if not session.get('is_admin'):
        return redirect('/admin/login')

    status = request.form['status']

    conn = sqlite3.connect('complaints.db')
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE complaints SET status = ? WHERE id = ?",
        (status, complaint_id)
    )
    cursor.execute(
    "INSERT INTO complaint_status_history (complaint_id, status, note) VALUES (?, ?, ?)",
    (complaint_id, status, 'Status updated by admin')
)

    conn.commit()
    conn.close()

    return redirect('/admin')
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = None

    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        if (username == os.environ.get('ADMIN_USERNAME')
                and password == os.environ.get('ADMIN_PASSWORD')):
            session.clear()
            session['is_admin'] = True
            return redirect('/admin')

        error =  'Incorrect username or password.'

    return render_template('admin_login.html', error=error)
if __name__ == '__main__':
    app.run(debug=True)
   
