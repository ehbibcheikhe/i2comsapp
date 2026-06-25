from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from models import db, Participant, User, Workshop, Auteur, WorkshopParticipant, AllowedDomain

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Accès refusé.', 'danger')
            return redirect(url_for('participant.dashboard'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total = Participant.query.count()
    auteurs = Participant.query.filter_by(type_participation='auteur').count()
    workshops_p = Participant.query.filter_by(type_participation='workshop').count()
    simples = Participant.query.filter_by(type_participation='simple').count()
    en_ligne = Auteur.query.filter_by(mode_participation='en_ligne').count()
    presentiel = Auteur.query.filter_by(mode_participation='presentiel').count()
    workshops = Workshop.query.all()
    participants = Participant.query.all()
    return render_template('admin/dashboard.html',
        total=total, auteurs=auteurs, workshops_p=workshops_p,
        simples=simples, en_ligne=en_ligne, presentiel=presentiel,
        workshops=workshops, participants=participants)


@admin_bp.route('/participants')
@login_required
@admin_required
def list_participants():
    type_filter = request.args.get('type', '')
    query = Participant.query
    if type_filter:
        query = query.filter_by(type_participation=type_filter)
    participants = query.all()
    return render_template('admin/participants.html', participants=participants, type_filter=type_filter)


@admin_bp.route('/participant/delete/<int:pid>', methods=['POST'])
@login_required
@admin_required
def delete_participant(pid):
    p = Participant.query.get_or_404(pid)
    user = p.user
    db.session.delete(p)
    db.session.delete(user)
    db.session.commit()
    flash('Participant supprimé.', 'success')
    return redirect(url_for('admin.list_participants'))


@admin_bp.route('/workshops', methods=['GET', 'POST'])
@login_required
@admin_required
def workshops():
    if request.method == 'POST':
        nom = request.form.get('nom')
        description = request.form.get('description')
        date = request.form.get('date')
        max_p = request.form.get('max_participants')
        max_p = int(max_p) if max_p and max_p.strip().isdigit() else None
        w = Workshop(nom=nom, description=description, date=date, max_participants=max_p)
        db.session.add(w)
        db.session.commit()
        flash('Workshop ajouté.', 'success')
        return redirect(url_for('admin.workshops'))
    all_ws = Workshop.query.all()
    return render_template('admin/workshops.html', workshops=all_ws)


@admin_bp.route('/workshop/delete/<int:wid>', methods=['POST'])
@login_required
@admin_required
def delete_workshop(wid):
    w = Workshop.query.get_or_404(wid)
    db.session.delete(w)
    db.session.commit()
    flash('Workshop supprimé.', 'success')
    return redirect(url_for('admin.workshops'))


@admin_bp.route('/author/approve/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def approve_author(user_id):
    u = User.query.get_or_404(user_id)
    u.status = 'accepted'
    u.rejection_reason = None
    db.session.commit()
    flash(f"Le compte de l'auteur {u.email} a été approuvé.", 'success')
    return redirect(url_for('admin.list_participants'))


@admin_bp.route('/author/reject/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def reject_author(user_id):
    u = User.query.get_or_404(user_id)
    reason = request.form.get('reason')
    u.status = 'rejected'
    u.rejection_reason = reason
    db.session.commit()
    
    try:
        from app import mail
        from flask_mail import Message
        msg = Message("Votre demande d'inscription a été refusée", recipients=[u.email])
        msg.body = f"Bonjour,\n\nVotre demande d'inscription en tant qu'auteur a été refusée.\n\nRaison : {reason}\n\nCordialement,\nL'équipe i2comsapp"
        mail.send(msg)
        flash(f"L'auteur {u.email} a été refusé. Un email lui a été envoyé.", 'warning')
    except Exception as e:
        flash(f"L'auteur a été refusé mais l'envoi de l'email a échoué.", 'warning')
        print(f"Error sending email: {e}")
        
    return redirect(url_for('admin.list_participants'))


@admin_bp.route('/domains', methods=['GET', 'POST'])
@login_required
@admin_required
def domains():
    if request.method == 'POST':
        domain = request.form.get('domain', '').strip().lower()
        # Remove @ if user included it
        if domain.startswith('@'):
            domain = domain[1:]
        if not domain or '.' not in domain:
            flash('Domaine invalide. Exemple: gmail.com', 'danger')
        elif AllowedDomain.query.filter_by(domain=domain).first():
            flash(f'Le domaine {domain} existe déjà.', 'warning')
        else:
            d = AllowedDomain(domain=domain)
            db.session.add(d)
            db.session.commit()
            flash(f'Domaine @{domain} ajouté avec succès.', 'success')
        return redirect(url_for('admin.domains'))
    all_domains = AllowedDomain.query.order_by(AllowedDomain.domain).all()
    return render_template('admin/domains.html', domains=all_domains)


@admin_bp.route('/domain/delete/<int:did>', methods=['POST'])
@login_required
@admin_required
def delete_domain(did):
    d = AllowedDomain.query.get_or_404(did)
    domain_name = d.domain
    db.session.delete(d)
    db.session.commit()
    flash(f'Domaine @{domain_name} supprimé.', 'success')
    return redirect(url_for('admin.domains'))
