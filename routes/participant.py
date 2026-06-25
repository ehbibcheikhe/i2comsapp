from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Participant, Auteur, WorkshopParticipant, Workshop

participant_bp = Blueprint('participant', __name__)


@participant_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('participant.dashboard'))
    return redirect(url_for('auth.login'))


@participant_bp.route('/dashboard')
@login_required
def dashboard():
    p = current_user.participant
    return render_template('participant/dashboard.html', participant=p)


@participant_bp.route('/complete-profile', methods=['GET', 'POST'])
@login_required
def complete_profile():
    if current_user.participant:
        return redirect(url_for('participant.dashboard'))
    workshops = Workshop.query.all()
    if request.method == 'POST':
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        whatsapp = request.form.get('whatsapp')
        institution = request.form.get('institution')
        pays = request.form.get('pays')
        type_p = request.form.get('type_participation')

        p = Participant(
            user_id=current_user.id,
            nom=nom, prenom=prenom,
            whatsapp=whatsapp,
            institution=institution,
            pays=pays,
            type_participation=type_p
        )
        db.session.add(p)
        db.session.flush()

        if type_p == 'auteur':
            ws_ids = request.form.getlist('workshops')
            ws_list = Workshop.query.filter(Workshop.id.in_(ws_ids)).all() if ws_ids else []
            # Check capacity for each selected workshop
            full_workshops = [ws.nom for ws in ws_list if ws.is_full]
            if full_workshops:
                db.session.rollback()
                flash(f"Les workshops suivants sont complets : {', '.join(full_workshops)}", 'danger')
                return redirect(url_for('participant.complete_profile'))
            auteur = Auteur(
                participant_id=p.id,
                article_id=request.form.get('article_id'),
                titre_article=request.form.get('titre_article'),
                topic=request.form.get('topic'),
                mode_participation=request.form.get('mode_participation'),
                workshops=ws_list
            )
            db.session.add(auteur)
            current_user.status = 'pending'
            msg = 'Inscription complétée. Votre compte est en attente de validation par un administrateur.'
            cat = 'info'
            should_logout = True
        elif type_p == 'workshop':
            ws_ids = request.form.getlist('workshops')
            ws_list = Workshop.query.filter(Workshop.id.in_(ws_ids)).all() if ws_ids else []
            # Check capacity for each selected workshop
            full_workshops = [ws.nom for ws in ws_list if ws.is_full]
            if full_workshops:
                db.session.rollback()
                flash(f"Les workshops suivants sont complets : {', '.join(full_workshops)}", 'danger')
                return redirect(url_for('participant.complete_profile'))
            wp = WorkshopParticipant(participant_id=p.id, workshops=ws_list)
            db.session.add(wp)
            current_user.status = 'accepted'
            msg = 'Inscription complétée avec succès !'
            cat = 'success'
            should_logout = False
        else:
            current_user.status = 'accepted'
            msg = 'Inscription complétée avec succès !'
            cat = 'success'
            should_logout = False

        db.session.commit()
        flash(msg, cat)
        if should_logout:
            from flask_login import logout_user
            logout_user()
            return redirect(url_for('auth.login'))
        return redirect(url_for('participant.dashboard'))
    return render_template('participant/complete_profile.html', workshops=workshops)


@participant_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    p = current_user.participant
    workshops = Workshop.query.all()
    if request.method == 'POST':
        if not p:
            return redirect(url_for('participant.complete_profile'))
        p.nom = request.form.get('nom')
        p.prenom = request.form.get('prenom')
        p.whatsapp = request.form.get('whatsapp')
        p.institution = request.form.get('institution')
        p.pays = request.form.get('pays')

        if p.type_participation == 'auteur' and p.auteur:
            p.auteur.article_id = request.form.get('article_id')
            p.auteur.titre_article = request.form.get('titre_article')
            p.auteur.topic = request.form.get('topic')
            p.auteur.mode_participation = request.form.get('mode_participation')
            ws_ids = request.form.getlist('workshops')
            p.auteur.workshops = Workshop.query.filter(Workshop.id.in_(ws_ids)).all() if ws_ids else []
            
            if current_user.status == 'rejected':
                current_user.status = 'pending'
                db.session.commit()
                flash('Profil mis à jour. Votre compte est à nouveau en attente de validation par un administrateur.', 'info')
                from flask_login import logout_user
                logout_user()
                return redirect(url_for('auth.login'))
                
        elif p.type_participation == 'workshop' and p.workshop_participant:
            ws_ids = request.form.getlist('workshops')
            p.workshop_participant.workshops = Workshop.query.filter(Workshop.id.in_(ws_ids)).all() if ws_ids else []

        db.session.commit()
        flash('Profil mis à jour avec succès.', 'success')
        return redirect(url_for('participant.profile'))
    return render_template('participant/profile.html', participant=p, workshops=workshops)
