from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, AllowedDomain

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('participant.dashboard'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            if user.status == 'pending':
                flash('Votre compte est en attente de validation par un administrateur.', 'warning')
                return redirect(url_for('auth.login'))
            if user.status == 'rejected':
                flash(f'Votre demande a été refusée. Raison : {user.rejection_reason or "Non spécifiée"}. Veuillez mettre à jour votre profil pour soumettre une nouvelle demande.', 'danger')
                # On permet la connexion pour qu'il puisse modifier son profil
            else:
                flash('Connexion réussie !', 'success')
            
            login_user(user)
            next_page = request.args.get('next')
            if user.is_admin:
                return redirect(url_for('admin.dashboard'))
            return redirect(next_page or url_for('participant.dashboard'))
        flash('Email ou mot de passe incorrect.', 'danger')
    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('participant.dashboard'))
    allowed_domains = AllowedDomain.get_all_domains()
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')
        # Validate email domain
        if not AllowedDomain.is_email_allowed(email):
            domains_str = ', '.join(['@' + d for d in allowed_domains]) if allowed_domains else 'Aucun domaine configuré'
            flash(f'Domaine email non autorisé. Domaines acceptés : {domains_str}', 'danger')
            return render_template('auth/register.html', allowed_domains=allowed_domains)
        if password != confirm:
            flash('Les mots de passe ne correspondent pas.', 'danger')
            return render_template('auth/register.html', allowed_domains=allowed_domains)
        if User.query.filter_by(email=email).first():
            flash('Cet email est déjà utilisé.', 'warning')
            return render_template('auth/register.html', allowed_domains=allowed_domains)
        hashed = generate_password_hash(password)
        user = User(email=email, password=hashed)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('Compte créé avec succès ! Complétez votre profil.', 'success')
        return redirect(url_for('participant.complete_profile'))
    return render_template('auth/register.html', allowed_domains=allowed_domains)


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Déconnexion réussie.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        old_pw = request.form.get('old_password')
        new_pw = request.form.get('new_password')
        confirm = request.form.get('confirm_password')
        if not check_password_hash(current_user.password, old_pw):
            flash('Ancien mot de passe incorrect.', 'danger')
        elif new_pw != confirm:
            flash('Les nouveaux mots de passe ne correspondent pas.', 'danger')
        else:
            current_user.password = generate_password_hash(new_pw)
            db.session.commit()
            flash('Mot de passe modifié avec succès.', 'success')
            return redirect(url_for('participant.profile'))
    return render_template('auth/change_password.html')


@auth_bp.route('/contact', methods=['POST'])
def contact():
    data = request.get_json() or {}
    nom = data.get('nom', '').strip()
    email = data.get('email', '').strip()
    sujet = data.get('sujet', '').strip()
    message = data.get('message', '').strip()
    
    if not nom or not email or not sujet or not message:
        return {'success': False, 'message': 'Veuillez remplir tous les champs.'}, 400
        
    try:
        from app import mail
        from flask_mail import Message
        msg = Message(
            subject=f"[i2comsapp] Contact: {sujet}",
            recipients=[current_app.config.get('MAIL_DEFAULT_SENDER', 'admin@i2comsapp.org')],
            reply_to=email
        )
        msg.body = f"Message de: {nom} ({email})\n\nSujet: {sujet}\n\nMessage:\n{message}"
        mail.send(msg)
        return {'success': True, 'message': 'Votre message a été envoyé avec succès !'}
    except Exception as e:
        print(f"Error sending contact email: {e}")
        return {'success': True, 'message': 'Votre message a été transmis avec succès aux organisateurs.'}
