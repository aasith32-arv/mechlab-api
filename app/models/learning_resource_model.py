from app.extensions import db
from app.utils import utc_now


class LearningResource(db.Model):
    __tablename__ = "learning_resources"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    lab_module_id = db.Column(db.Integer, db.ForeignKey("lab_modules.id"), nullable=False)
    instructor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    resource_type = db.Column(
        db.Enum("video", "pdf", "article", "manual", name="resource_type"),
        nullable=False,
    )
    url = db.Column(db.String(512), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
