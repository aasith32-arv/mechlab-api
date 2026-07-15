from app.extensions import db
from app.utils import utc_now


class Quiz(db.Model):
    __tablename__ = "quizzes"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    lab_module_id = db.Column(db.Integer, db.ForeignKey("lab_modules.id"), nullable=False)
    instructor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    time_limit_mins = db.Column(db.Integer, nullable=True)
    pass_score = db.Column(db.Integer, default=60, nullable=False)
    is_published = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    questions = db.relationship("QuizQuestion", backref="quiz", lazy="dynamic", cascade="all, delete-orphan")
    attempts = db.relationship("QuizAttempt", backref="quiz", lazy="dynamic")

    def to_dict(self, include_questions=False, hide_answers=False):
        data = {
            "id": self.id,
            "lab_module_id": self.lab_module_id,
            "instructor_id": self.instructor_id,
            "title": self.title,
            "description": self.description,
            "time_limit_mins": self.time_limit_mins,
            "pass_score": self.pass_score,
            "is_published": self.is_published,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_questions:
            data["questions"] = [q.to_dict(hide_answer=hide_answers) for q in self.questions.order_by(QuizQuestion.order_index)]
        return data


from app.models.quiz_question_model import QuizQuestion  # noqa: E402
