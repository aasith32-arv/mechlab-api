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
