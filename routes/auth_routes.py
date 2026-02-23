from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from config import get_connection

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


# ==============================
# REGISTER ORGANIZATION + ADMIN
# ==============================
@auth_bp.route('/register', methods=['GET', 'POST'])
def register_organization():
    if request.method == 'POST':
        org_name   = request.form['organizationName'].strip()
        admin_name = request.form['adminName'].strip()
        email      = request.form['email'].strip().lower()
        password   = request.form['password']
        phone      = request.form.get('phone', '').strip()

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return redirect(url_for('auth.register_organization'))

        hashed_password = generate_password_hash(password)
        db = get_connection()

        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
                if cursor.fetchone():
                    flash('Email already registered. Please login.', 'error')
                    return redirect(url_for('auth.register_organization'))

                cursor.execute("INSERT INTO organizations (name) VALUES (%s)", (org_name,))
                org_id = cursor.lastrowid

                cursor.execute("""
                    INSERT INTO users (org_id, full_name, email, password, phone, role)
                    VALUES (%s, %s, %s, %s, %s, 'ADMIN')
                """, (org_id, admin_name, email, hashed_password, phone))

            db.commit()
            flash('Organization registered successfully! Please login.', 'success')
            return redirect(url_for('auth.login'))

        except Exception as e:
            db.rollback()
            flash(f'Registration failed: {str(e)}', 'error')
            return redirect(url_for('auth.register_organization'))

        finally:
            db.close()

    return render_template('auth/register_org.html')


# ==============================
# LOGIN
# ==============================
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('auth.redirect_by_role'))

    if request.method == 'POST':
        email    = request.form['email'].strip().lower()
        password = request.form['password']

        db = get_connection()
        try:
            with db.cursor() as cursor:
                cursor.execute("""
                    SELECT u.*, o.name as org_name
                    FROM users u
                    JOIN organizations o ON u.org_id = o.id
                    WHERE u.email = %s
                """, (email,))
                user = cursor.fetchone()

                if user and check_password_hash(user['password'], password):
                    session['user_id'] = user['id']
                    session['org_id']  = user['org_id']
                    session['role']    = user['role']
                    session['name']    = user['full_name']
                    session['email']   = user['email']
                    session['company'] = user['org_name']

                    flash(f'Welcome back, {user["full_name"]}!', 'success')
                    return redirect(url_for('auth.redirect_by_role'))
                else:
                    flash('Invalid email or password.', 'error')

        finally:
            db.close()

    return render_template('auth/login.html')


# ==============================
# ROLE-BASED REDIRECT
# ==============================
@auth_bp.route('/redirect')
def redirect_by_role():
    role = session.get('role')
    if role == 'ADMIN':
        return redirect(url_for('admin.dashboard'))
    elif role == 'MANAGER':
        return redirect(url_for('manager.dashboard'))
    elif role == 'super_admin':
        return redirect(url_for('super_admin.dashboard'))
    elif role == 'EMPLOYEE':
        return redirect(url_for('employee.dashboard'))
    return redirect(url_for('auth.login'))


# ==============================
# LOGOUT
# ==============================
@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))