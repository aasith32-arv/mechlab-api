"""Seed demo data for AI Mechanical Virtual Lab viva demo."""
import json
from datetime import timedelta

from app import create_app
from app.extensions import db
from app.models.user_model import User
from app.models.lab_module_model import LabModule
from app.models.equipment_model import Equipment
from app.models.experiment_model import Experiment
from app.models.experiment_equipment_model import ExperimentEquipment
from app.models.experiment_session_model import ExperimentSession
from app.models.session_step_model import SessionStep
from app.models.quiz_model import Quiz
from app.models.quiz_question_model import QuizQuestion
from app.models.assignment_model import Assignment
from app.models.progress_record_model import ProgressRecord
from app.utils import utc_now


def seed():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        admin = User(
            email="admin@mechlab.test",
            full_name="Platform Admin",
            institution="Uki Vavuniya",
            program="mechanical",
            role="admin",
        )
        admin.set_password("Admin123")

        instructor = User(
            email="instructor@mechlab.test",
            full_name="Dr. Kumar",
            institution="Uki Vavuniya",
            program="mechanical",
            role="instructor",
        )
        instructor.set_password("Instructor123")

        aasith = User(
            email="aasith@mechlab.test",
            full_name="Aasith N.M.",
            institution="Uki Vavuniya",
            program="mechanical",
            role="student",
        )
        aasith.set_password("ChangeMe123")

        siva = User(
            email="siva@mechlab.test",
            full_name="Siva R.",
            institution="Uki Vavuniya",
            program="automobile",
            role="student",
        )
        siva.set_password("ChangeMe123")

        db.session.add_all([admin, instructor, aasith, siva])
        db.session.flush()

        equipment_data = [
            ("Lathe Machine", "lathe-machine", "manufacturing"),
            ("Milling Machine", "milling-machine", "manufacturing"),
            ("Four-Stroke Engine", "four-stroke-engine", "automotive"),
            ("Piston Assembly", "piston-assembly", "automotive"),
            ("Crankshaft", "crankshaft", "automotive"),
            ("Brake System Unit", "brake-system-unit", "automotive"),
        ]
        equipment = {}
        for name, slug, category in equipment_data:
            item = Equipment(
                name=name,
                slug=slug,
                category=category,
                description=f"{name} for virtual lab simulations.",
                safety_notes="Always wear safety goggles and follow lab protocols.",
                is_active=True,
            )
            db.session.add(item)
            equipment[slug] = item
        db.session.flush()

        ic_engines = LabModule(
            instructor_id=instructor.id,
            name="IC Engines",
            slug="ic-engines",
            description="Internal combustion engine fundamentals and assembly.",
            difficulty="intermediate",
            is_published=True,
        )
        manufacturing = LabModule(
            instructor_id=instructor.id,
            name="Manufacturing Processes",
            slug="manufacturing",
            description="Lathe, milling, and drilling operations.",
            difficulty="beginner",
            is_published=True,
        )
        db.session.add_all([ic_engines, manufacturing])
        db.session.flush()

        experiment = Experiment(
            lab_module_id=ic_engines.id,
            instructor_id=instructor.id,
            title="Four-Stroke Engine Assembly",
            description="Assemble a four-stroke engine using virtual equipment.",
            duration_mins=45,
            max_score=100,
            simulation_type="assembly",
            is_published=True,
        )
        db.session.add(experiment)
        db.session.flush()

        links = [
            ExperimentEquipment(
                experiment_id=experiment.id,
                equipment_id=equipment["four-stroke-engine"].id,
                role="primary",
                step_order=1,
                instructions="Clean and inspect the engine block before assembly.",
            ),
            ExperimentEquipment(
                experiment_id=experiment.id,
                equipment_id=equipment["piston-assembly"].id,
                role="primary",
                step_order=2,
                instructions="Insert piston rings with correct orientation and lubrication.",
            ),
            ExperimentEquipment(
                experiment_id=experiment.id,
                equipment_id=equipment["crankshaft"].id,
                role="secondary",
                step_order=3,
                instructions="Align crankshaft with piston connecting rods.",
            ),
        ]
        db.session.add_all(links)
        db.session.flush()

        session = ExperimentSession(
            student_id=aasith.id,
            experiment_id=experiment.id,
            status="in_progress",
        )
        db.session.add(session)
        db.session.flush()

        step1 = SessionStep(
            experiment_session_id=session.id,
            experiment_equipment_id=links[0].id,
            step_number=1,
            action_description="Engine block cleaned and inspected",
            student_input="Surface degreased, no cracks found",
            expected_outcome="Clean engine block ready for assembly",
            ai_feedback="Excellent preparation. Block is ready for piston installation.",
            is_correct=True,
            score_awarded=15,
            completed_at=utc_now(),
        )
        step2 = SessionStep(
            experiment_session_id=session.id,
            experiment_equipment_id=links[1].id,
            step_number=2,
            action_description="Student mounted piston without oiling rings",
            student_input="Ring gap aligned at 90°",
            expected_outcome="Rings lubricated, gap staggered at 120° intervals",
            ai_feedback="Piston rings should be lubricated before insertion to prevent scoring.",
            is_correct=False,
            score_awarded=5,
            completed_at=utc_now(),
        )
        db.session.add_all([step1, step2])

        quiz = Quiz(
            lab_module_id=ic_engines.id,
            instructor_id=instructor.id,
            title="IC Engine Fundamentals",
            description="Assessment on internal combustion engine concepts.",
            pass_score=60,
            is_published=True,
        )
        db.session.add(quiz)
        db.session.flush()

        questions = [
            ("What are the four strokes of an IC engine?", "multiple_choice",
             json.dumps(["Intake, Compression, Power, Exhaust", "Start, Run, Stop, Idle"]),
             "Intake, Compression, Power, Exhaust"),
            ("The crankshaft converts linear motion to rotational motion.", "true_false", None, "true"),
            ("What component seals the combustion chamber?", "short_answer", None, "piston rings"),
            ("Which stroke draws the air-fuel mixture into the cylinder?", "multiple_choice",
             json.dumps(["Intake", "Exhaust", "Compression"]), "Intake"),
            ("Engine block serves as the structural foundation.", "true_false", None, "true"),
        ]
        for i, (text, qtype, options, answer) in enumerate(questions):
            db.session.add(QuizQuestion(
                quiz_id=quiz.id,
                question_text=text,
                question_type=qtype,
                options=options,
                correct_answer=answer,
                points=1,
                order_index=i,
            ))

        assignment = Assignment(
            instructor_id=instructor.id,
            student_id=siva.id,
            experiment_id=experiment.id,
            due_at=utc_now() + timedelta(days=3),
            status="assigned",
            notes="Complete the four-stroke engine assembly before the due date.",
        )
        db.session.add(assignment)

        progress = ProgressRecord(
            student_id=aasith.id,
            lab_module_id=ic_engines.id,
            experiments_total=1,
            experiments_done=0,
            avg_score=0.0,
            quizzes_passed=0,
            last_activity_at=utc_now(),
        )
        db.session.add(progress)

        db.session.commit()
        print("Seed complete.")
        print("  admin@mechlab.test / Admin123")
        print("  instructor@mechlab.test / Instructor123")
        print("  aasith@mechlab.test / ChangeMe123")
        print("  siva@mechlab.test / ChangeMe123")


if __name__ == "__main__":
    seed()
