from app.extensions import db
from app.utils import utc_now


class LabModule(db.Model):
    __tablename__ = "lab_modules"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    instructor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(255), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    difficulty = db.Column(db.Enum("beginner", "intermediate", "advanced", name="module_difficulty"), nullable=False)
    thumbnail_url = db.Column(db.String(512), nullable=True)
    is_published = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    experiments = db.relationship("Experiment", backref="lab_module", lazy="dynamic")
    learning_resources = db.relationship("LearningResource", backref="lab_module", lazy="dynamic")
    quizzes = db.relationship("Quiz", backref="lab_module", lazy="dynamic")
    progress_records = db.relationship("ProgressRecord", backref="lab_module", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "instructor_id": self.instructor_id,
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "difficulty": self.difficulty,
            "thumbnail_url": self.thumbnail_url,
            "is_published": self.is_published,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
