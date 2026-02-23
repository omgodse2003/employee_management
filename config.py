import pymysql
import os

# ── App Config ──
SECRET_KEY = "your-secret-key-here"
DEBUG = True
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

def get_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="omgodse200378",
        database="employee_management",
        cursorclass=pymysql.cursors.DictCursor
    )