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

    uploader = db.relationship("User", foreign_keys=[instructor_id])

    def to_dict(self):
        return {
            "id": self.id,
            "lab_module_id": self.lab_module_id,
            "instructor_id": self.instructor_id,
            "title": self.title,
            "resource_type": self.resource_type,
            "url": self.url,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
