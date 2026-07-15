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
        nullable=False,
    )
    submitted_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "quiz_id": self.quiz_id,
            "answers": self.answers,
            "score": self.score,
            "percentage": self.percentage,
            "passed": self.passed,
            "status": self.status,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
