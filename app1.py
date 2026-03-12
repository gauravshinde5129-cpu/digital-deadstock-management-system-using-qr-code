from flask import Flask, render_template, request, redirect
import sqlite3
import qrcode
import os

app = Flask(__name__)

# database connection
def db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# create table first time
def create_table():
    conn = db()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS computers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        computer_no TEXT,
        model TEXT,
        cpu_no TEXT,
        processor TEXT,
        cpu_serial TEXT,
        cpu_status TEXT,
        monitor_no TEXT,
        monitor_serial TEXT,
        monitor_status TEXT,
        location TEXT,
        purchase_year TEXT,
        supplier TEXT,
        deadstock_page TEXT,
        image TEXT,
        qr TEXT
    )
    """)
    conn.commit()

create_table()


# dashboard
@app.route("/")
def dashboard():

    conn = db()
    computers = conn.execute("SELECT * FROM computers").fetchall()

    return render_template("dashboard.html", computers=computers)


# add computer
@app.route("/add", methods=["GET","POST"])
def add():

    if request.method == "POST":

        computer_no = request.form['computer_no']
        model = request.form['model']
        cpu_no = request.form['cpu_no']
        processor = request.form['processor']
        cpu_serial = request.form['cpu_serial']
        cpu_status = request.form['cpu_status']
        monitor_no = request.form['monitor_no']
        monitor_serial = request.form['monitor_serial']
        monitor_status = request.form['monitor_status']
        location = request.form['location']
        purchase_year = request.form['purchase_year']
        supplier = request.form['supplier']
        deadstock_page = request.form['deadstock_page']

        image = request.files['image']
        image_path = "static/uploads/" + image.filename
        image.save(image_path)

        conn = db()

        conn.execute("""
        INSERT INTO computers(
        computer_no,model,cpu_no,processor,cpu_serial,cpu_status,
        monitor_no,monitor_serial,monitor_status,
        location,purchase_year,supplier,deadstock_page,image
        )
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,(computer_no,model,cpu_no,processor,cpu_serial,cpu_status,
             monitor_no,monitor_serial,monitor_status,
             location,purchase_year,supplier,deadstock_page,image_path))

        conn.commit()

        computer_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

        url = f"http://localhost:5000/computer/{computer_id}"

        qr = qrcode.make(url)

        qr_path = f"static/qrcodes/{computer_id}.png"

        qr.save(qr_path)

        conn.execute("UPDATE computers SET qr=? WHERE id=?",(qr_path,computer_id))
        conn.commit()

        return redirect("/")

    return render_template("add_computer.html")


# public page (QR page)
@app.route("/computer/<id>")
def computer(id):

    conn = db()

    data = conn.execute("SELECT * FROM computers WHERE id=?",(id,)).fetchone()

    return render_template("computer.html", data=data)


if __name__ == "__main__":
    app.run(debug=True)