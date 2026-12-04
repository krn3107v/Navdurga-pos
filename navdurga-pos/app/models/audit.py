from app.extensions import db
from datetime import datetime


class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    action = db.Column(db.String(200), nullable=False)
    module = db.Column(db.String(100))
    reference_id = db.Column(db.Integer)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='activity_logs')

    @classmethod
    def log(cls, user_id, action, module=None, reference_id=None, details=None, ip=None):
        entry = cls(
            user_id=user_id,
            action=action,
            module=module,
            reference_id=reference_id,
            details=details,
            ip_address=ip
        )
        db.session.add(entry)
        db.session.commit()

    def __repr__(self):
        return f'<ActivityLog {self.action}>'


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    table_name = db.Column(db.String(100))
    record_id = db.Column(db.Integer)
    action = db.Column(db.Enum('INSERT', 'UPDATE', 'DELETE'), nullable=False)
    old_values = db.Column(db.JSON)
    new_values = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='audit_logs')
