from flask import Blueprint, request, session, redirect
from config import get_connection

leave_bp = Blueprint('leave', __name__)

@leave_bp.route('/apply_leave', methods=['POST'])
def apply_leave():
    db = get_connection()
    user_id = session.get('user_id')
    org_id = session.get('org_id')
    leave_type = request.form['leave_type']
    start_date = request.form['start_date']
    end_date = request.form['end_date']
    reason = request.form['reason']

    with db.cursor() as cursor:
        cursor.execute("""
            INSERT INTO leave_requests
            (organization_id, user_id, leave_type_id, start_date, end_date, status, reason)
            VALUES (%s, %s, %s, %s, %s, 'PENDING', %s)
        """, (org_id, user_id, leave_type, start_date, end_date, reason))

    db.commit()
    return redirect('/employee/dashboard')