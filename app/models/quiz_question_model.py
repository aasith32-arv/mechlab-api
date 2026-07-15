from app.extensions import db
from app.utils import utc_now


class QuizQuestion(db.Model):
    __tablename__ = "quiz_questions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(
        db.Enum("multiple_choice", "true_false", "short_answer", name="question_type"),
        nullable=False,
    )
    options = db.Column(db.Text, nullable=True)
    correct_answer = db.Column(db.Text, nullable=False)
    points = db.Column(db.Integer, default=1, nullable=False)
    order_index = db.Column(db.Integer, default=0, nullable=False)
