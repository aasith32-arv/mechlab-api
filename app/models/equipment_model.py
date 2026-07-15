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
