from app.extensions import db
from app.utils import utc_now


class Experiment(db.Model):
    __tablename__ = "experiments"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    lab_module_id = db.Column(db.Integer, db.ForeignKey("lab_modules.id"), nullable=False)
    instructor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    duration_mins = db.Column(db.Integer, nullable=False)
    max_score = db.Column(db.Integer, default=100, nullable=False)
    simulation_type = db.Column(
        db.Enum("procedure", "troubleshooting", "assembly", "measurement", name="simulation_type"),
        nullable=False,
    )
    is_published = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    equipment_links = db.relationship("ExperimentEquipment", backref="experiment", lazy="dynamic", cascade="all, delete-orphan")
    sessions = db.relationship("ExperimentSession", backref="experiment", lazy="dynamic")
    assignments = db.relationship("Assignment", backref="experiment", lazy="dynamic")

    def to_dict(self, include_equipment=False):
        data = {
            "id": self.id,
            "lab_module_id": self.lab_module_id,
            "instructor_id": self.instructor_id,
            "title": self.title,
            "description": self.description,
            "duration_mins": self.duration_mins,
            "max_score": self.max_score,
            "simulation_type": self.simulation_type,
            "is_published": self.is_published,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_equipment:
            data["equipment_links"] = [link.to_dict(include_equipment=True) for link in self.equipment_links]
        return data
