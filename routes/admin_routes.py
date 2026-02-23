from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash
from config import get_connection
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


# ==============================
# DECORATOR
# ==============================
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first.', 'error')
            return redirect(url_for('auth.login'))
        if session.get('role') != 'ADMIN':
            flash('Access denied.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


# ==============================
# DASHBOARD
# ==============================
@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    db = get_connection()
    try:
        with db.cursor() as cursor:
            org_id = session['org_id']

            cursor.execute("SELECT COUNT(*) as count FROM users WHERE org_id=%s AND role='MANAGER'", (org_id,))
            total_managers = cursor.fetchone()['count']

            cursor.execute("SELECT COUNT(*) as count FROM users WHERE org_id=%s AND role='EMPLOYEE'", (org_id,))
            total_employees = cursor.fetchone()['count']

            cursor.execute("""
                SELECT u.id, u.full_name, u.email, u.phone, u.created_at,
                       COUNT(e.id) as emp_count
                FROM users u
                LEFT JOIN users e ON e.manager_id = u.id
                WHERE u.org_id=%s AND u.role='MANAGER'
                GROUP BY u.id ORDER BY u.created_at DESC LIMIT 5
            """, (org_id,))
            recent_managers = cursor.fetchall()

            cursor.execute("""
                SELECT u.id, u.full_name, u.email, u.created_at,
                       m.full_name as manager_name,
                       ed.department, ed.designation, ed.employee_code
                FROM users u
                LEFT JOIN users m ON u.manager_id = m.id
                LEFT JOIN employee_details ed ON ed.user_id = u.id
                WHERE u.org_id=%s AND u.role='EMPLOYEE'
                ORDER BY u.created_at DESC LIMIT 5
            """, (org_id,))
            recent_employees = cursor.fetchall()

        return render_template('admin/dashboard.html',
                               total_managers=total_managers,
                               total_employees=total_employees,
                               recent_managers=recent_managers,
                               recent_employees=recent_employees)
    finally:
        db.close()


# ==============================
# CREATE MANAGER
# ==============================
@admin_bp.route('/create-manager', methods=['GET', 'POST'])
@admin_required
def create_manager():
    if request.method == 'POST':
        full_name = request.form['full_name'].strip()
        email     = request.form['email'].strip().lower()
        phone     = request.form.get('phone', '').strip()
        password  = request.form['password']

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return redirect(url_for('admin.create_manager'))

        db = get_connection()
        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT id FROM users WHERE email=%s", (email,))
                if cursor.fetchone():
                    flash('Email already registered.', 'error')
                    return redirect(url_for('admin.create_manager'))

                cursor.execute("""
                    INSERT INTO users (org_id, full_name, email, password, phone, role, manager_id)
                    VALUES (%s, %s, %s, %s, %s, 'MANAGER', NULL)
                """, (session['org_id'], full_name, email, generate_password_hash(password), phone))

            db.commit()
            flash(f'Manager {full_name} created successfully!', 'success')
            return redirect(url_for('admin.list_managers'))
        except Exception as e:
            db.rollback()
            flash(f'Error: {str(e)}', 'error')
        finally:
            db.close()

    return render_template('admin/create_manager.html')


# ==============================
# LIST MANAGERS
# ==============================
@admin_bp.route('/managers')
@admin_required
def list_managers():
    db = get_connection()
    try:
        with db.cursor() as cursor:
            cursor.execute("""
                SELECT u.id, u.full_name, u.email, u.phone, u.created_at,
                       COUNT(e.id) as employee_count
                FROM users u
                LEFT JOIN users e ON e.manager_id = u.id AND e.role='EMPLOYEE'
                WHERE u.org_id=%s AND u.role='MANAGER'
                GROUP BY u.id ORDER BY u.created_at DESC
            """, (session['org_id'],))
            managers = cursor.fetchall()
        return render_template('admin/managers.html', managers=managers)
    finally:
        db.close()


# ==============================
# LIST EMPLOYEES
# ==============================
@admin_bp.route('/employees')
@admin_required
def list_employees():
    db = get_connection()
    try:
        with db.cursor() as cursor:
            cursor.execute("""
                SELECT u.id, u.full_name, u.email, u.phone, u.created_at,
                       m.full_name as manager_name,
                       ed.department, ed.designation, ed.employee_code
                FROM users u
                LEFT JOIN users m ON u.manager_id = m.id
                LEFT JOIN employee_details ed ON ed.user_id = u.id
                WHERE u.org_id=%s AND u.role='EMPLOYEE'
                ORDER BY u.created_at DESC
            """, (session['org_id'],))
            employees = cursor.fetchall()
        return render_template('admin/employees.html', employees=employees)
    finally:
        db.close()


# ==============================
# DELETE USER
# ==============================
@admin_bp.route('/delete-user/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):
    db = get_connection()
    try:
        with db.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE id=%s AND org_id=%s", (user_id, session['org_id']))
            if not cursor.fetchone():
                flash('User not found.', 'error')
                return redirect(url_for('admin.dashboard'))
            cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
        db.commit()
        flash('User deleted successfully.', 'success')
    except Exception as e:
        db.rollback()
        flash(f'Error: {str(e)}', 'error')
    finally:
        db.close()
    return redirect(url_for('admin.list_managers'))