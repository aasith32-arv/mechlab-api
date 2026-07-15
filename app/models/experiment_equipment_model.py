from app.extensions import db
from app.utils import utc_now


class ExperimentEquipment(db.Model):
    __tablename__ = "experiment_equipment"
    __table_args__ = (db.UniqueConstraint("experiment_id", "equipment_id", name="uq_experiment_equipment"),)

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    experiment_id = db.Column(db.Integer, db.ForeignKey("experiments.id"), nullable=False)
    equipment_id = db.Column(db.Integer, db.ForeignKey("equipment.id"), nullable=False)
    role = db.Column(db.Enum("primary", "secondary", "tool", name="equipment_role"), nullable=False)
    step_order = db.Column(db.Integer, default=1, nullable=False)
    instructions = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    def to_dict(self, include_equipment=False):
        data = {
            "id": self.id,
            "experiment_id": self.experiment_id,
            "equipment_id": self.equipment_id,
            "role": self.role,
            "step_order": self.step_order,
            "instructions": self.instructions,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_equipment and self.equipment:
            data["equipment"] = self.equipment.to_dict()
        return data
