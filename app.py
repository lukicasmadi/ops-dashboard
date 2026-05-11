from flask import Flask, render_template, request, redirect, send_file
from werkzeug.utils import secure_filename
import os
import sqlite3
import pandas as pd

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# DASHBOARD
@app.route('/')
def dashboard():

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    total = cursor.execute(
        'SELECT COUNT(*) FROM invoices'
    ).fetchone()[0]

    pending = cursor.execute(
        "SELECT COUNT(*) FROM invoices WHERE status='Pending'"
    ).fetchone()[0]

    approved = cursor.execute(
        "SELECT COUNT(*) FROM invoices WHERE status='Approved'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        total=total,
        pending=pending,
        approved=approved
    )

# VIEW INVOICES
@app.route('/invoices')
def invoices():

    search = request.args.get('search', '')
    status = request.args.get('status', '')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    query = '''
    SELECT * FROM invoices
    WHERE
    (invoice_number LIKE ? OR vendor LIKE ?)
    '''

    params = [f'%{search}%', f'%{search}%']

    if status:
        query += ' AND status = ?'
        params.append(status)

    cursor.execute(query, params)

    data = cursor.fetchall()

    conn.close()

    return render_template(
        'invoices.html',
        invoices=data
    )

@app.route('/export')
def export_excel():

    conn = sqlite3.connect('database.db')

    df = pd.read_sql_query(
        'SELECT * FROM invoices',
        conn
    )

    conn.close()

    file_name = 'invoice_report.xlsx'

    df.to_excel(
        file_name,
        index=False
    )

    return send_file(
        file_name,
        as_attachment=True
    )

# ADD INVOICE
@app.route('/add', methods=['GET', 'POST'])
def add_invoice():

    if request.method == 'POST':

        invoice_number = request.form['invoice_number']
        vendor = request.form['vendor']
        amount = request.form['amount']
        due_date = request.form['due_date']

        status = 'Pending'

        file = request.files['invoice_file']

        file_name = ''

        if file:

            file_name = secure_filename(file.filename)

            file.save(
                os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    file_name
                )
            )

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute(
            'SELECT * FROM invoices WHERE invoice_number=?',
            (invoice_number,)
        )

        existing = cursor.fetchone()

        if existing:
            return 'Duplicate Invoice Number Detected!'

        cursor.execute(
            '''
            INSERT INTO invoices
            VALUES (NULL, ?, ?, ?, ?, ?, ?)
            ''',
            (
                invoice_number,
                vendor,
                amount,
                due_date,
                status,
                file_name
            )
        )

        conn.commit()
        conn.close()

        return redirect('/invoices')

    return render_template('add_invoice.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):

    return send_file(
        os.path.join(
            app.config['UPLOAD_FOLDER'],
            filename
        )
    )

# UPDATE STATUS
@app.route('/update_status/<int:id>/<status>')
def update_status(id, status):

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute(
        'UPDATE invoices SET status=? WHERE id=?',
        (status, id)
    )

    conn.commit()
    conn.close()

    return redirect('/invoices')

if __name__ == '__main__':
    app.run(debug=True)