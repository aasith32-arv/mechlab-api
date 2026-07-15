from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db
from app.utils import utc_now


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum("admin", "instructor", "student", name="user_role"), default="student", nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    institution = db.Column(db.String(255), nullable=False)
    program = db.Column(db.Enum("mechanical", "automobile", "vocational", name="user_program"), nullable=False)
    avatar_url = db.Column(db.String(512), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    lab_modules = db.relationship("LabModule", backref="instructor", lazy="dynamic")
    experiments = db.relationship("Experiment", backref="instructor", lazy="dynamic")
    quizzes = db.relationship("Quiz", backref="instructor", lazy="dynamic")
    sessions = db.relationship("ExperimentSession", backref="student", lazy="dynamic", foreign_keys="ExperimentSession.student_id")
    quiz_attempts = db.relationship("QuizAttempt", backref="student", lazy="dynamic")
    progress_records = db.relationship("ProgressRecord", backref="student", lazy="dynamic")
    ai_conversations = db.relationship("AIConversation", backref="user", lazy="dynamic")

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "role": self.role,
            "full_name": self.full_name,
            "institution": self.institution,
            "program": self.program,
            "avatar_url": self.avatar_url,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
