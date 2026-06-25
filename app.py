from flask import Flask
from flask_login import LoginManager
from flask_mail import Mail
from models import db, User
from routes.auth import auth_bp
from routes.participant import participant_bp
from routes.admin import admin_bp
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'i2comsapp_secret_2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///i2comsapp.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Mail configuration
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@i2comsapp.org')
app.config['MAIL_SUPPRESS_SEND'] = not bool(os.environ.get('MAIL_USERNAME'))  # Suppress real sending if no credentials

db.init_app(app)
mail = Mail(app)


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(participant_bp, url_prefix='/')
app.register_blueprint(admin_bp, url_prefix='/admin')

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
