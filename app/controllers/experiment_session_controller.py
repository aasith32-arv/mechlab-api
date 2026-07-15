from flask import jsonify, request
from flask_jwt_extended import get_jwt_identity, get_jwt

from app.extensions import db
from app.middleware import owner_or_roles
from app.models.experiment_session_model import ExperimentSession
from app.models.session_step_model import SessionStep
from app.models.experiment_model import Experiment
from app.models.experiment_equipment_model import ExperimentEquipment
from app.models.assignment_model import Assignment
from app.models.user_model import User
from app.models.progress_record_model import ProgressRecord
from app.services import ai_service
from app.utils import utc_now
from app.utils.csv_utils import rows_to_csv_response
from app.utils.pdf_utils import document_pdf_response, table_pdf_response


def _update_progress(student_id, experiment):
    module_id = experiment.lab_module_id
    total = Experiment.query.filter_by(lab_module_id=module_id, is_published=True).count()
    completed = ExperimentSession.query.join(Experiment).filter(
        ExperimentSession.student_id == student_id,
        ExperimentSession.status == "completed",
        Experiment.lab_module_id == module_id,
    ).count()
    scores = [
        s.score for s in ExperimentSession.query.join(Experiment).filter(
            ExperimentSession.student_id == student_id,
            ExperimentSession.status == "completed",
            Experiment.lab_module_id == module_id,
            ExperimentSession.score.isnot(None),
        ).all()
    ]
    avg = sum(scores) / len(scores) if scores else 0.0

