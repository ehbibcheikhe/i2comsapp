"""
Script pour créer ou réinitialiser le compte administrateur
Exécuter après avoir lancé l'application ou pour réinitialiser le mot de passe :
    python create_admin.py
"""
import sys
from app import app, db
from models import User
from werkzeug.security import generate_password_hash

# Éviter les erreurs d'encodage sur Windows
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

with app.app_context():
    db.create_all()

    # Vérifier si admin existe déjà
    admin = User.query.filter_by(email='admin@i2comsapp.org').first()
    if admin:
        admin.password = generate_password_hash('Admin@1234')
        admin.is_admin = True
        admin.status = 'accepted'
        db.session.commit()
        print("[*] Le compte admin existant a ete reinitialise avec succes !")
    else:
        admin = User(
            email='admin@i2comsapp.org',
            password=generate_password_hash('Admin@1234'),
            is_admin=True,
            status='accepted'
        )
        db.session.add(admin)
        db.session.commit()
        print("[*] Compte admin cree avec succes !")
        
    print("   Email    : admin@i2comsapp.org")
    print("   Password : Admin@1234")
    print("   Changez le mot de passe apres la premiere connexion !")

