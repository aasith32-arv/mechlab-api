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
