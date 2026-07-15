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
