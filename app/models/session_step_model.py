from app.extensions import db
from app.utils import utc_now


class SessionStep(db.Model):
    __tablename__ = "session_steps"
    __table_args__ = (db.UniqueConstraint("experiment_session_id", "step_number", name="uq_session_step"),)

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    experiment_session_id = db.Column(db.Integer, db.ForeignKey("experiment_sessions.id"), nullable=False)
    experiment_equipment_id = db.Column(db.Integer, db.ForeignKey("experiment_equipment.id"), nullable=True)
    step_number = db.Column(db.Integer, nullable=False)
    action_description = db.Column(db.Text, nullable=False)
    student_input = db.Column(db.Text, nullable=True)
    expected_outcome = db.Column(db.Text, nullable=True)
    ai_feedback = db.Column(db.Text, nullable=True)
    is_correct = db.Column(db.Boolean, nullable=True)
    score_awarded = db.Column(db.Integer, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    equipment_link = db.relationship("ExperimentEquipment", backref="session_steps")

    def to_dict(self):
        return {
            "id": self.id,
            "experiment_session_id": self.experiment_session_id,
            "experiment_equipment_id": self.experiment_equipment_id,
            "step_number": self.step_number,
            "action_description": self.action_description,
            "student_input": self.student_input,
            "expected_outcome": self.expected_outcome,
            "ai_feedback": self.ai_feedback,
            "is_correct": self.is_correct,
            "score_awarded": self.score_awarded,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
