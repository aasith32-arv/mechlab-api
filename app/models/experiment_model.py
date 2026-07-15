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
