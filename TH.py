from flask import Flask, render_template, request, session
import random
import mysql.connector

app = Flask(__name__)

# Database connection
conn = mysql.connector.connect(
    host="127.0.0.1",
    user="root",
    password="root",
    database="trailor_system"
)
cursor = conn.cursor(dictionary=True)
cursor.execute(" CREATE DATABASE IF NOT EXISTS trailor_system ")
cursor.execute("USE trailor_system")
# Ensure table exists
cursor.execute("""
    CREATE TABLE IF NOT EXISTS trailor_system (
        id INT AUTO_INCREMENT PRIMARY KEY,
        first_name VARCHAR(50),
        last_name VARCHAR(50),
        student_number VARCHAR(20),
        email_address VARCHAR(100) UNIQUE,
        password VARCHAR(255),
        account_type ENUM('user', 'admin')
    )
""")
conn.commit()
@app.route('/')
def welcome():
    return render_template("index.html")
@app.route("/admin", methods=["GET"])
def admin():
    return render_template("admin.html")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        email_address = request.form['email_address']
        password = request.form['password']

        cursor.execute("""
            SELECT * FROM trailor_system
            WHERE email_address = %s 
        """, (email_address,))
        user = cursor.fetchone()

        if user:
            if user['password'] == password:
                session['user_name'] = user['first_name']  # Optional: to show welcome on sensor pages
                return render_template(booking.html)
        else:
            return render_template("login.html")



@app.route('/signup', methods=['POST', 'GET'])
def signup():
    if request.method == "POST":
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        student_number = request.form['student_number']
        email_address = request.form['email_address']
        password = request.form['password']
        account_type= request.form['account_type']

        try:
            cursor.execute("""
                INSERT INTO trailor_system (first_name, last_name, student_number, email_address, password), account_type)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (first_name, last_name, student_number, email_address, password, account_type))
            conn.commit()
       
            return render_template("login.html")
    
        except mysql.connector.Error as err:
            return render_template("signup.html")
    else:
        return render_template("signup.html")


@app.route("/light")
def light():
    session.clear()

    cursor.execute("SELECT Timestamp, LDR FROM sensordata ORDER BY Timestamp DESC")
    data = cursor.fetchall()

    
    Timestamp = [row['Timestamp'] for row in data]
    H = [row['LDR'] for row in data]

    
    zip_data = zip(Timestamp,H)
    
    return render_template("LDR.html", zip_data=zip_data)

@app.route('/logout')
def logout():
    session.clear()
    return render_template('index.html')

# Global flag to track sensor state
sensor_enabled = False  

# Simulated IR sensor function
def read_ir_sensor():
    distance = round(random.uniform(20.0, 100.0), 2)
    status = "intruder" if distance <= 50 else "clear"
    return distance, status

@app.route('/motion', methods=['GET', 'POST'])
def motion():
    session.clear()

    cursor.execute("SELECT Timestamp, infrared FROM sensordata ORDER BY Timestamp DESC")
    data = cursor.fetchall()

    
    Timestamp = [row['Timestamp'] for row in data]
    H = [row['Infrared'] for row in data]

    
    zip_data = zip(Timestamp,H)
    
    return render_template("infrared.html", zip_data=zip_data)
@app.route('/humidity')
def humidity():
    session.clear()

    cursor.execute("SELECT Timestamp, Humidity FROM sensordata ORDER BY Timestamp DESC")
    data = cursor.fetchall()

    
    Timestamp = [row['Timestamp'] for row in data]
    H = [row['humidity'] for row in data]

    
    zip_data = zip(Timestamp,H)
    
    return render_template("humidity.html", zip_data=zip_data)

@app.route("/Temperature_in", methods=['GET'])
def temperature_in():
    session.clear()

    cursor.execute("SELECT Timestamp, Temperature_in FROM sensordata ORDER BY Timestamp DESC")
    data = cursor.fetchall()

    
    Timestamp = [row['Timestamp'] for row in data]
    H = [row['Temperature_in'] for row in data]

    
    zip_data = zip(Timestamp,H)
    
    return render_template("temperature_in.html", zip_data=zip_data)

@app.route("/Temperature_out", methods=['GET'])
def temperature_out():
    session.clear()

    cursor.execute("SELECT Timestamp, Temperature_out FROM sensordata ORDER BY Timestamp DESC")
    data = cursor.fetchall()

    
    Timestamp = [row['Timestamp'] for row in data]
    H = [row['Temperature_out'] for row in data]

    
    zip_data = zip(Timestamp,H)
    
    return render_template("temperature_out.html", zip_data=zip_data)

if __name__ == "__main__":
    app.run(debug=True)