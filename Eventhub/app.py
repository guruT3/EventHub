from flask import Flask, redirect, render_template, request, url_for, session, flash
import mysql.connector
from forms import ContactForm,EventRegistrationForm

app = Flask(__name__)
app.secret_key = "my_secret_key"

# Database connection
def get_connection():
    con = mysql.connector.connect(
        host='127.0.0.1',
        user='root',
        password='Guru2006@',
        database='eventhubdb'
    )
    return con

# Home page
@app.route("/")
def index():
    return render_template("index.html")

# SIGNUP - Show form and save data
@app.route("/signup", methods=['GET', 'POST'])
def signup():
    if request.method == 'GET':
        return render_template("signup.html")
    
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        roll_no = request.form['roll_no']
        phone = request.form['phone']
        
        con = get_connection()
        cursor = con.cursor()
        
        query = "INSERT INTO signup (name, email, password, roll_no, phone) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (name, email, password, roll_no, phone))
        con.commit()
        
        cursor.close()
        con.close()
        
        flash('Signup successful! Please login.', 'success')
        return redirect("/login")


@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template("login.html")
    
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        con = get_connection()
        cursor = con.cursor()
        
        query = "SELECT * FROM signup WHERE email=%s AND password=%s"
        cursor.execute(query, (email, password))
        user = cursor.fetchone()
        
        if user:
            # Store user info in session including roll number
            session['user_id'] = user[0]      # id
            session['user_name'] = user[1]    # name
            session['user_email'] = user[2]   # email
            session['user_roll'] = user[4]    # roll_no (4th index)
            
            # Save login record
            query2 = "INSERT INTO login (email, password) VALUES (%s, %s)"
            cursor.execute(query2, (email, password))
            con.commit()
            
            cursor.close()
            con.close()
            
            return redirect("/")
        else:
            cursor.close()
            con.close()
            
            flash('Wrong email or password!', 'error')
            return redirect("/login")


@app.route("/events")
def events():
    if 'user_id' not in session:
        return redirect("/login")
    
    con = get_connection()
    cursor = con.cursor(dictionary=True)
    
    # Fetch all upcoming events
    query = """
        SELECT id, event_name, description, category, event_image, 
               event_date, event_time, venue, sponsor_club, rules,
               max_participants, current_participants, status
        FROM events 
        WHERE status = 'upcoming'
        ORDER BY event_date ASC
    """
    cursor.execute(query)
    events_list = cursor.fetchall()
    
    # Convert timedelta to time format
    from datetime import datetime, timedelta
    for event in events_list:
        if isinstance(event['event_time'], timedelta):
            # Convert timedelta to time string
            total_seconds = int(event['event_time'].total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            event['event_time'] = f"{hours:02d}:{minutes:02d}:00"
    
    cursor.close()
    con.close()
    
    return render_template("events.html", name=session['user_name'], events=events_list)



# Add this route to your app.py file
# Import at the top: from forms import ContactForm, EventRegistrationForm

@app.route("/apply/<int:event_id>", methods=['GET', 'POST'])
def apply(event_id):
    # Check if user is logged in
    if 'user_id' not in session:
        flash('Please login to register for events', 'error')
        return redirect("/login")
    
    form = EventRegistrationForm()
    
    # Get event details
    con = get_connection()
    cursor = con.cursor(dictionary=True)
    
    query = "SELECT * FROM events WHERE id = %s"
    cursor.execute(query, (event_id,))
    event = cursor.fetchone()
    
    if not event:
        cursor.close()
        con.close()
        flash('Event not found!', 'error')
        return redirect("/events")
    
    # Check if already registered
    check_query = "SELECT * FROM event_registrations WHERE event_id = %s AND user_id = %s"
    cursor.execute(check_query, (event_id, session['user_id']))
    existing_registration = cursor.fetchone()
    
    if existing_registration:
        cursor.close()
        con.close()
        flash('You are already registered for this event!', 'warning')
        return redirect("/events")
    
    # Check if event is full
    if event['current_participants'] >= event['max_participants']:
        cursor.close()
        con.close()
        flash('Sorry, this event is full!', 'error')
        return redirect("/events")
    
    # Pre-fill form with user data on GET request
    if request.method == 'GET':
        form.event_id.data = event_id
        form.name.data = session.get('user_name', '')
        form.email.data = session.get('user_email', '')
        form.roll_no.data = session.get('user_roll', '')
    
    if form.validate_on_submit():
        try:
            # Insert registration
            insert_query = """
                INSERT INTO event_registrations 
                (event_id, user_id, name, email, roll_no, phone, department, year, 
                 team_name, team_size, special_requirements) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            values = (
                event_id,
                session['user_id'],
                form.name.data,
                form.email.data,
                form.roll_no.data,
                form.phone.data,
                form.department.data,
                form.year.data,
                form.team_name.data if form.team_name.data else None,
                form.team_size.data if form.team_size.data else 1,
                form.special_requirements.data if form.special_requirements.data else None
            )
            
            cursor.execute(insert_query, values)
            
            # Update participant count
            update_query = """
                UPDATE events 
                SET current_participants = current_participants + 1 
                WHERE id = %s
            """
            cursor.execute(update_query, (event_id,))
            
            con.commit()
            cursor.close()
            con.close()
            
            flash(f'Successfully registered for {event["event_name"]}!', 'success')
            return redirect(url_for('certificate', event_id=event_id))
            
        except mysql.connector.Error as err:
            cursor.close()
            con.close()
            flash(f'Registration failed: {err}', 'error')
            return redirect(f"/apply/{event_id}")
    
    cursor.close()
    con.close()
    
    return render_template('event_registration.html', form=form, event=event)




@app.route("/certificate/<int:event_id>")
def certificate(event_id):
    if 'user_id' not in session:
        flash('Please login to view your certificate', 'error')
        return redirect("/login")
    
    con = get_connection()
    cursor = con.cursor(dictionary=True)
    
    # Get registration details
    reg_query = """
        SELECT * FROM event_registrations 
        WHERE event_id = %s AND user_id = %s
    """
    cursor.execute(reg_query, (event_id, session['user_id']))
    registration = cursor.fetchone()
    
    if not registration:
        cursor.close()
        con.close()
        flash('No registration found for this event!', 'error')
        return redirect("/events")
    
    # Get event details
    event_query = "SELECT * FROM events WHERE id = %s"
    cursor.execute(event_query, (event_id,))
    event = cursor.fetchone()
    
    cursor.close()
    con.close()
    
    return render_template('certificate.html', registration=registration, event=event)











    
@app.route("/services")
def services():
    return render_template("services.html")

@app.route("/about")
def about():
    return render_template("about.html", title="Aboutus")

@app.route("/calender")
def calender():
    return render_template("calender.html", title="Event calender")



@app.route("/contact", methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    
    if form.validate_on_submit():
        name = form.name.data
        email = form.email.data
        phone = form.phone.data
        subject = form.subject.data
        message = form.message.data
        
        con = get_connection()
        cursor = con.cursor()
        
        try:
            query = """
                INSERT INTO contact (name, email, phone, subject, message) 
                VALUES (%s, %s, %s, %s, %s)
            """
            values = (name, email, phone, subject, message)
            cursor.execute(query, values)
            con.commit()
            
            cursor.close()
            con.close()
            
            flash('Thank you for contacting us! We will get back to you soon.', 'success')
            return redirect(url_for('contact'))
            
        except mysql.connector.Error as err:
            cursor.close()
            con.close()
            flash(f'Error: {err}', 'error')
            return redirect(url_for('contact'))
    
    return render_template('contact.html', form=form)







ADMIN_EMAIL = "demo@gmail.com"
ADMIN_PASSWORD = "demo"


@app.route("/organizer", methods=['GET', 'POST'])
def organizer():
    # Step 1: Handle admin login form
    if request.method == 'POST' and 'admin_login' in request.form:
        email = request.form.get('admin_email')
        password = request.form.get('admin_password')
        if email == ADMIN_EMAIL and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash('Welcome, Admin!', 'success')
        else:
            flash('Invalid admin credentials!', 'error')
        return redirect("/organizer")

    # Step 2: Handle admin logout
    if request.method == 'POST' and 'admin_logout' in request.form:
        session.pop('admin_logged_in', None)
        flash('Admin logged out.', 'success')
        return redirect("/organizer")

    # Step 3: If not logged in, show login gate
    if not session.get('admin_logged_in'):
        return render_template("organizer.html", logged_in=False)

    con = get_connection()
    cursor = con.cursor(dictionary=True)

    # ── Handle POST actions ──
    if request.method == 'POST':

        action = request.form.get('action')

        # Add new event
        if action == 'add_event':
            cursor.execute("""
                INSERT INTO events (event_name, description, category, event_image,
                    event_date, event_time, venue, sponsor_club, rules, max_participants, status)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'upcoming')
            """, (
                request.form['event_name'],
                request.form['description'],
                request.form['category'],
                request.form.get('event_image', ''),
                request.form['event_date'],
                request.form['event_time'],
                request.form['venue'],
                request.form['sponsor_club'],
                request.form.get('rules', ''),
                request.form.get('max_participants', 100)
            ))
            con.commit()
            flash('Event added successfully!', 'success')
            cursor.close(); con.close()
            return redirect("/organizer")

        # Delete event
        if action == 'delete_event':
            event_id = request.form.get('event_id')
            cursor.execute("DELETE FROM event_registrations WHERE event_id = %s", (event_id,))
            cursor.execute("DELETE FROM events WHERE id = %s", (event_id,))
            con.commit()
            flash('Event deleted!', 'success')
            cursor.close(); con.close()
            return redirect("/organizer")

        # Update event status
        if action == 'update_status':
            cursor.execute("UPDATE events SET status=%s WHERE id=%s",
                           (request.form['status'], request.form['event_id']))
            con.commit()
            flash('Event status updated!', 'success')
            cursor.close(); con.close()
            return redirect("/organizer")

        # Delete user
        if action == 'delete_user':
            user_id = request.form.get('user_id')
            cursor.execute("DELETE FROM event_registrations WHERE user_id = %s", (user_id,))
            cursor.execute("DELETE FROM signup WHERE id = %s", (user_id,))
            con.commit()
            flash('User deleted!', 'success')
            cursor.close(); con.close()
            return redirect("/organizer")

    # ── Fetch dashboard data ──
    cursor.execute("SELECT * FROM events ORDER BY event_date DESC")
    all_events = cursor.fetchall()

    cursor.execute("SELECT id, name, email, roll_no, phone, created_at FROM signup ORDER BY created_at DESC")
    all_users = cursor.fetchall()

    cursor.execute("""
        SELECT er.*, e.event_name, s.name as student_name
        FROM event_registrations er
        JOIN events e ON er.event_id = e.id
        JOIN signup s ON er.user_id = s.id
        ORDER BY er.registration_date DESC
    """)
    all_registrations = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) as cnt FROM events")
    total_events = cursor.fetchone()['cnt']

    cursor.execute("SELECT COUNT(*) as cnt FROM signup")
    total_users = cursor.fetchone()['cnt']

    cursor.execute("SELECT COUNT(*) as cnt FROM event_registrations")
    total_regs = cursor.fetchone()['cnt']

    cursor.execute("SELECT COUNT(*) as cnt FROM contact")
    total_contacts = cursor.fetchone()['cnt']

    cursor.execute("SELECT * FROM contact ORDER BY created_at DESC")
    all_contacts = cursor.fetchall()

    cursor.close()
    con.close()

    return render_template("organizer.html",
        logged_in=True,
        all_events=all_events,
        all_users=all_users,
        all_registrations=all_registrations,
        all_contacts=all_contacts,
        total_events=total_events,
        total_users=total_users,
        total_regs=total_regs,
        total_contacts=total_contacts
    )























































































@app.route("/logout")
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect("/login")

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)