from flask import Flask, redirect, url_for
from config import SECRET_KEY, DEBUG, UPLOAD_FOLDER, MAX_CONTENT_LENGTH
import os

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

from routes.auth_routes  import auth_bp
from routes.admin_routes import admin_bp      # ← UNCOMMENTED

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)              # ← UNCOMMENTED

# Uncomment as you build each section:
# from routes.manager_routes  import manager_bp
# from routes.employee_routes import employee_bp
# from routes.leave_routes    import leave_bp
# app.register_blueprint(manager_bp)
# app.register_blueprint(employee_bp)
# app.register_blueprint(leave_bp)

@app.route('/')
def index():
    return redirect(url_for('auth.login'))

if __name__ == '__main__':
    app.run(debug=DEBUG, host='0.0.0.0', port=5000)