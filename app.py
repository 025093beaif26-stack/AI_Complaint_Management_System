from flask import Flask, render_template, request, redirect 
import joblib
import sqlite3

app = Flask(__name__)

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
            conn.close()

    return render_template(
        'track_complaint.html',
        complaint=complaint,
        searched=searched
    )


@app.route('/admin')
def admin():

    conn = sqlite3.connect('complaints.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints")
    complaints = cursor.fetchall()

    conn.close()

    return render_template('admin.html', complaints=complaints)
@app.route('/update_status/<int:complaint_id>', methods=['POST'])
def update_status(complaint_id):

    status = request.form['status']

    conn = sqlite3.connect('complaints.db')
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE complaints SET status = ? WHERE id = ?",
        (status, complaint_id)
    )

    conn.commit()
    conn.close()

    return redirect('/admin')
if __name__ == '__main__':
    app.run(debug=True)
