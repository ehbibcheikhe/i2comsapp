# i2comsapp — Plateforme de gestion des participations

## 🛠️ Stack Technique
- **Backend** : Flask (Python)
- **Frontend** : HTML + CSS + Bootstrap 5 + JavaScript
- **Base de données** : MySQL

---

## 📁 Structure du projet

```
i2comsapp/
├── app.py                  # Point d'entrée Flask
├── models.py               # Modèles SQLAlchemy (BDD)
├── create_admin.py         # Script création compte admin
├── requirements.txt        # Dépendances Python
├── database.sql            # Script SQL (optionnel)
├── routes/
│   ├── __init__.py
│   ├── auth.py             # Login / Register / Logout / Change Password
│   ├── participant.py      # Dashboard / Profil / Inscription
│   └── admin.py            # Gestion admin
├── templates/
│   ├── base.html           # Template de base (navbar, flash messages)
│   ├── auth/
│   │   ├── login.html
│   │   ├── register.html
│   │   └── change_password.html
│   ├── participant/
│   │   ├── dashboard.html
│   │   ├── complete_profile.html
│   │   └── profile.html
│   └── admin/
│       ├── dashboard.html
│       ├── participants.html
│       └── workshops.html
└── static/
    ├── css/style.css
    └── js/main.js
```

---

## 🚀 Installation et lancement

### 1. Prérequis
- Python 3.10+
- MySQL installé et démarré
- pip

### 2. Cloner / décompresser le projet
```bash
cd i2comsapp
```

### 3. Créer un environnement virtuel
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 4. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 5. Configurer la base de données MySQL

Ouvrir `app.py` et modifier la ligne :
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/i2comsapp_db'
```
→ Remplacer `root` et le mot de passe vide par vos identifiants MySQL.

Créer la base de données :
```sql
CREATE DATABASE i2comsapp_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 6. Initialiser les tables et créer l'admin
```bash
python create_admin.py
```
Sortie attendue :
```
✅ Compte admin créé avec succès !
   Email    : admin@i2comsapp.org
   Password : Admin@1234
```

### 7. Lancer l'application
```bash
python app.py
```
Ouvrir le navigateur : **http://localhost:5000**

---

## 👤 Comptes par défaut

| Rôle | Email | Mot de passe |
|------|-------|-------------|
| Admin | admin@i2comsapp.org | Admin@1234 |

> ⚠️ Changez le mot de passe admin après la première connexion !

---

## 🔑 Fonctionnalités

### Participant
- ✅ Inscription avec email + mot de passe
- ✅ Choix du type de participation (Auteur / Workshop / Simple)
- ✅ Formulaire spécifique selon le type
- ✅ Dashboard personnel
- ✅ Modification du profil
- ✅ Changement de mot de passe

### Administrateur
- ✅ Tableau de bord avec statistiques et graphiques
- ✅ Liste des participants avec filtrage par type
- ✅ Suppression de participants
- ✅ Gestion des workshops (ajout / suppression)

---

## 🗄️ Modèle de données

```
User ──────────── Participant
                      │
          ┌───────────┼───────────┐
          │           │           │
        Auteur   WorkshopP.   (simple)
          │           │
          └───── Workshop ────────┘
              (many-to-many)
```

---

## ⚙️ Configuration production

Pour déployer en production :
1. Changer `SECRET_KEY` dans `app.py`
2. Désactiver le mode debug : `app.run(debug=False)`
3. Utiliser Gunicorn : `gunicorn -w 4 app:app`
4. Configurer Nginx comme reverse proxy
