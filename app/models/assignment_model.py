from app.extensions import db
from app.utils import utc_now


class Assignment(db.Model):
    __tablename__ = "assignments"
    __table_args__ = (db.UniqueConstraint("student_id", "experiment_id", name="uq_assignment"),)

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    instructor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    experiment_id = db.Column(db.Integer, db.ForeignKey("experiments.id"), nullable=False)
    due_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(
        db.Enum("assigned", "in_progress", "completed", "overdue", name="assignment_status"),
        default="assigned",
        nullable=False,
    )
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    instructor = db.relationship("User", foreign_keys=[instructor_id])
    assigned_student = db.relationship("User", foreign_keys=[student_id])

    def to_dict(self):
        return {
            "id": self.id,
            "instructor_id": self.instructor_id,
            "student_id": self.student_id,
            "experiment_id": self.experiment_id,
            "due_at": self.due_at.isoformat() if self.due_at else None,
            "status": self.status,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
