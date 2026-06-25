from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# Table d'association auteur <-> workshop
auteur_workshop = db.Table('auteur_workshop',
    db.Column('auteur_id', db.Integer, db.ForeignKey('auteur.id')),
    db.Column('workshop_id', db.Integer, db.ForeignKey('workshop.id'))
)

# Table d'association workshop_participant <-> workshop
wp_workshop = db.Table('wp_workshop',
    db.Column('wp_id', db.Integer, db.ForeignKey('workshop_participant.id')),
    db.Column('workshop_id', db.Integer, db.ForeignKey('workshop.id'))
)


class User(UserMixin, db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='incomplete')
    rejection_reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relations
    participant = db.relationship('Participant', backref='user', uselist=False, cascade='all, delete-orphan')


class Participant(db.Model):
    __tablename__ = 'participant'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    whatsapp = db.Column(db.String(30))
    institution = db.Column(db.String(200))
    pays = db.Column(db.String(100))
    type_participation = db.Column(db.String(20), nullable=False)  # auteur / workshop / simple

    # Relations polymorphiques
    auteur = db.relationship('Auteur', backref='participant', uselist=False, cascade='all, delete-orphan')
    workshop_participant = db.relationship('WorkshopParticipant', backref='participant', uselist=False, cascade='all, delete-orphan')


class Workshop(db.Model):
    __tablename__ = 'workshop'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.String(50))
    max_participants = db.Column(db.Integer, nullable=True)  # None = unlimited

    @property
    def current_registrations(self):
        """Total number of registered participants (auteurs + workshop participants)"""
        return len(self.auteurs) + len(self.workshop_participants)

    @property
    def remaining_spots(self):
        """Remaining available spots, None if unlimited"""
        if self.max_participants is None:
            return None
        return max(0, self.max_participants - self.current_registrations)

    @property
    def is_full(self):
        """True if the workshop has reached its max capacity"""
        if self.max_participants is None:
            return False
        return self.current_registrations >= self.max_participants


class Auteur(db.Model):
    __tablename__ = 'auteur'
    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer, db.ForeignKey('participant.id'), nullable=False)
    article_id = db.Column(db.String(50))
    titre_article = db.Column(db.String(300))
    topic = db.Column(db.String(200))
    mode_participation = db.Column(db.String(20))  # en_ligne / presentiel
    workshops = db.relationship('Workshop', secondary=auteur_workshop, backref='auteurs')


class WorkshopParticipant(db.Model):
    __tablename__ = 'workshop_participant'
    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer, db.ForeignKey('participant.id'), nullable=False)
    workshops = db.relationship('Workshop', secondary=wp_workshop, backref='workshop_participants')


class AllowedDomain(db.Model):
    __tablename__ = 'allowed_domain'
    id = db.Column(db.Integer, primary_key=True)
    domain = db.Column(db.String(100), unique=True, nullable=False)  # ex: gmail.com
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @staticmethod
    def is_email_allowed(email):
        """Check if the email's domain is in the allowed list"""
        if not email or '@' not in email:
            return False
        domain = email.split('@')[1].lower().strip()
        return AllowedDomain.query.filter_by(domain=domain).first() is not None

    @staticmethod
    def get_all_domains():
        """Return list of all allowed domain strings"""
        return [d.domain for d in AllowedDomain.query.order_by(AllowedDomain.domain).all()]
