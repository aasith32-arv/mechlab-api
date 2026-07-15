from app.extensions import db
from app.utils import utc_now


class ExperimentSession(db.Model):
    __tablename__ = "experiment_sessions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    experiment_id = db.Column(db.Integer, db.ForeignKey("experiments.id"), nullable=False)
    assignment_id = db.Column(db.Integer, db.ForeignKey("assignments.id"), nullable=True)
    status = db.Column(
        db.Enum("in_progress", "completed", "abandoned", name="session_status"),
        default="in_progress",
        nullable=False,
    )
    score = db.Column(db.Integer, nullable=True)
    ai_summary = db.Column(db.Text, nullable=True)
    started_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    steps = db.relationship("SessionStep", backref="session", lazy="dynamic", cascade="all, delete-orphan")

    def to_dict(self, include_steps=False):
        data = {
            "id": self.id,
            "student_id": self.student_id,
            "experiment_id": self.experiment_id,
            "assignment_id": self.assignment_id,
            "status": self.status,
            "score": self.score,
            "ai_summary": self.ai_summary,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_steps:
            data["steps"] = [s.to_dict() for s in self.steps.order_by(SessionStep.step_number)]
        return data


from app.models.session_step_model import SessionStep  # noqa: E402
