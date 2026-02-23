from flask import Blueprint, render_template, session, redirect, request
from config import get_connection

manager_bp = Blueprint('manager', __name__, url_prefix='/manager')

@manager_bp.route('/dashboard')
def dashboard():
    if session.get('role') != 'MANAGER':
        return redirect('/login')

    return render_template('manager/dashboard.html')


@manager_bp.route('/create_employee', methods=['POST'])
def create_employee():
    db = get_connection()
    name = request.form['name']
    email = request.form['email']
    org_id = session.get('org_id')
    manager_id = session.get('user_id')

    with db.cursor() as cursor:
        cursor.execute("""
            INSERT INTO users (organization_id, full_name, email, role, manager_id)
            VALUES (%s, %s, %s, 'EMPLOYEE', %s)
        """, (org_id, name, email, manager_id))

    db.commit()
    return redirect('/manager/dashboard')