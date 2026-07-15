from app.extensions import db
from app.utils import utc_now


class Equipment(db.Model):
    __tablename__ = "equipment"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), unique=True, nullable=False)
    slug = db.Column(db.String(255), unique=True, nullable=False)
    category = db.Column(
        db.Enum("manufacturing", "automotive", "thermal", "fluid", "material", name="equipment_category"),
        nullable=False,
    )
    description = db.Column(db.Text, nullable=True)
    model_3d_url = db.Column(db.String(512), nullable=True)
    operation_steps = db.Column(db.Text, nullable=True)
    safety_notes = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    experiment_links = db.relationship("ExperimentEquipment", backref="equipment", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "category": self.category,
            "description": self.description,
            "model_3d_url": self.model_3d_url,
            "operation_steps": self.operation_steps,
            "safety_notes": self.safety_notes,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
