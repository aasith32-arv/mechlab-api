from app.extensions import db
from app.utils import utc_now


class ProgressRecord(db.Model):
    __tablename__ = "progress_records"
    __table_args__ = (db.UniqueConstraint("student_id", "lab_module_id", name="uq_progress"),)

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    lab_module_id = db.Column(db.Integer, db.ForeignKey("lab_modules.id"), nullable=False)
    experiments_total = db.Column(db.Integer, default=0, nullable=False)
    experiments_done = db.Column(db.Integer, default=0, nullable=False)
    avg_score = db.Column(db.Float, default=0.0, nullable=False)
    quizzes_passed = db.Column(db.Integer, default=0, nullable=False)
    last_activity_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "lab_module_id": self.lab_module_id,
            "experiments_total": self.experiments_total,
            "experiments_done": self.experiments_done,
            "avg_score": self.avg_score,
            "quizzes_passed": self.quizzes_passed,
            "last_activity_at": self.last_activity_at.isoformat() if self.last_activity_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
