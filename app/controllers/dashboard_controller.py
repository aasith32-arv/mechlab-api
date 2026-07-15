from flask import jsonify
from flask_jwt_extended import get_jwt_identity, get_jwt

from app.models.user_model import User
from app.models.lab_module_model import LabModule
from app.models.experiment_model import Experiment
from app.models.experiment_session_model import ExperimentSession
from app.models.quiz_model import Quiz
from app.models.quiz_attempt_model import QuizAttempt
from app.models.assignment_model import Assignment
from app.models.progress_record_model import ProgressRecord
from app.utils.pdf_utils import document_pdf_response


def get_dashboard():
    user_id = int(get_jwt_identity())
    claims = get_jwt()
    role = claims.get("role")
