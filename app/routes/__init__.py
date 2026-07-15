from app.routes.auth_routes import auth_bp
from app.routes.user_routes import users_bp
from app.routes.lab_module_routes import lab_modules_bp
from app.routes.equipment_routes import equipment_bp
from app.routes.experiment_routes import experiments_bp
from app.routes.experiment_session_routes import sessions_bp
from app.routes.quiz_routes import quizzes_bp
from app.routes.quiz_question_routes import quiz_questions_bp
from app.routes.quiz_attempt_routes import quiz_attempts_bp
from app.routes.learning_resource_routes import resources_bp
from app.routes.assignment_routes import assignments_bp
from app.routes.progress_routes import progress_bp
from app.routes.dashboard_routes import dashboard_bp
from app.routes.assistant_routes import assistant_bp, tools_bp


def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(lab_modules_bp)
    app.register_blueprint(equipment_bp)
    app.register_blueprint(experiments_bp)
    app.register_blueprint(sessions_bp)
    app.register_blueprint(quizzes_bp)
    app.register_blueprint(quiz_questions_bp)
    app.register_blueprint(quiz_attempts_bp)
    app.register_blueprint(resources_bp)
    app.register_blueprint(assignments_bp)
    app.register_blueprint(progress_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(assistant_bp)
    app.register_blueprint(tools_bp)
