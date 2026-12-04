from app.extensions import db
from datetime import datetime


class Setting(db.Model):
    __tablename__ = 'settings'
    id = db.Column(db.Integer, primary_key=True)
    key_name = db.Column(db.String(100), nullable=False, unique=True)
    value = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @classmethod
    def get(cls, key, default=None):
        setting = cls.query.filter_by(key_name=key).first()
        return setting.value if setting else default

    @classmethod
    def set(cls, key, value):
        setting = cls.query.filter_by(key_name=key).first()
        if setting:
            setting.value = value
        else:
            setting = cls(key_name=key, value=value)
            db.session.add(setting)
        db.session.commit()

    @classmethod
    def get_all_as_dict(cls):
        settings = cls.query.all()
        return {s.key_name: s.value for s in settings}

    def __repr__(self):
        return f'<Setting {self.key_name}={self.value}>'
