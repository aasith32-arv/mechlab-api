from app.extensions import db
from app.utils import utc_now


class AIConversation(db.Model):
    __tablename__ = "ai_conversations"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    experiment_session_id = db.Column(db.Integer, db.ForeignKey("experiment_sessions.id"), nullable=True)
    role = db.Column(db.Enum("user", "assistant", name="ai_role"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    session = db.relationship("ExperimentSession", backref="ai_messages")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "experiment_session_id": self.experiment_session_id,
            "role": self.role,
            "message": self.message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
