from flask import Blueprint, render_template

employee_bp = Blueprint('employee', __name__, url_prefix='/employee')

@employee_bp.route('/dashboard')
def dashboard():
    return "Employee Dashboard"