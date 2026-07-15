from app.extensions import db
from app.utils import utc_now


class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"
    __table_args__ = (db.UniqueConstraint("student_id", "quiz_id", name="uq_quiz_attempt"),)

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    answers = db.Column(db.Text, default="{}", nullable=False)
    score = db.Column(db.Integer, nullable=True)
    percentage = db.Column(db.Float, nullable=True)
    passed = db.Column(db.Boolean, nullable=True)
    status = db.Column(
        db.Enum("in_progress", "submitted", "graded", name="attempt_status"),
        default="in_progress",
