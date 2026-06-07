# extensions.py — kept for compatibility; core app uses models.db directly
# If you refactor to a multi-blueprint structure, import db and login_manager from here.
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'main.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'error'
