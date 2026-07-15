import json
import logging

from flask import current_app

logger = logging.getLogger(__name__)


def _mock_mode():
    return not current_app.config.get("ANTHROPIC_API_KEY")


def is_mock_mode():
    return _mock_mode()


def _call_claude(system_prompt, user_prompt, expect_json=False):
    if _mock_mode():
        return None
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=current_app.config["ANTHROPIC_API_KEY"])
        message = client.messages.create(
            model=current_app.config.get("CLAUDE_MODEL", "claude-3-5-sonnet-20241022"),
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        text = message.content[0].text
        if expect_json:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(text[start:end])
        return text
    except Exception as exc:
        logger.exception("Claude API call failed: %s", exc)
        return None


def analyze_step(experiment, equipment_link, action_description, student_input, prior_steps):
    equipment_name = equipment_link.equipment.name if equipment_link and equipment_link.equipment else "General"
    role = equipment_link.role if equipment_link else "primary"
    instructions = equipment_link.instructions if equipment_link else ""

    if _mock_mode():
        is_correct = "without oil" not in action_description.lower()
        return {
            "ai_feedback": (
                "Mock analysis: Step evaluated against expected procedure. "
                + ("Good technique observed." if is_correct else "Review lubrication and ring orientation.")
            ),
            "is_correct": is_correct,
            "score_awarded": 10 if is_correct else 5,
            "expected_outcome": instructions or "Follow equipment-specific instructions for this step.",
        }

    payload = {
        "experiment_title": experiment.title,
        "equipment": equipment_name,
        "role": role,
        "instructions": instructions,
        "action_description": action_description,
        "student_input": student_input or "",
        "prior_steps": prior_steps or [],
    }
    system = (
        "You are a mechanical engineering lab instructor. Analyze the student action "
        "and respond with JSON only: ai_feedback, is_correct, score_awarded, expected_outcome."
    )
    result = _call_claude(system, json.dumps(payload), expect_json=True)
    if result:
        return {
            "ai_feedback": result.get("ai_feedback", ""),
            "is_correct": result.get("is_correct"),
            "score_awarded": result.get("score_awarded", 0),
            "expected_outcome": result.get("expected_outcome", ""),
        }
    return None


def generate_session_summary(session, steps):
    if _mock_mode():
        total = sum(s.score_awarded or 0 for s in steps)
        return (
            f"Mock session summary for experiment session #{session.id}. "
            f"Completed {len(steps)} steps with total score {total}. "
            "Review any incorrect steps and retry for improvement."
        )

    step_lines = [
        f"Step {s.step_number}: {s.action_description} — {'correct' if s.is_correct else 'needs work'}"
        for s in steps
    ]
    system = "Write a concise performance narrative for a virtual lab session."
    user = f"Experiment session {session.id}, score {session.score}. Steps:\n" + "\n".join(step_lines)
    result = _call_claude(system, user)
    return result or "Session completed. AI summary unavailable."


def chat_assistant(message, context=None):
    context = context or {}
    if _mock_mode():
        module = context.get("module_name", "the lab module")
        return (
            f"Mock assistant: In {module}, focus on safety and procedure order. "
            f"Regarding your question — {message[:120]} — consult the equipment instructions and retry the step."
        )

    system = "You are a helpful mechanical engineering learning assistant for a virtual lab."
    user = json.dumps({"message": message, "context": context})
    result = _call_claude(system, user)
    return result or "AI assistant is temporarily unavailable."


def suggest_quiz_questions(topic, module_name, count=5):
    count = min(max(int(count or 5), 1), 10)
    if _mock_mode():
        return [
            {
                "question_text": f"What is a key concept in {topic} for {module_name}?",
                "question_type": "multiple_choice",
                "options": json.dumps(["Option A", "Option B", "Option C", "Option D"]),
                "correct_answer": "Option A",
                "points": 1,
            }
            for _ in range(count)
        ]

    system = "Suggest quiz questions as a JSON array with question_text, question_type, options, correct_answer, points."
    user = f"Topic: {topic}. Module: {module_name}. Count: {count}."
    result = _call_claude(system, user, expect_json=False)
    if result:
        try:
            start = result.find("[")
            end = result.rfind("]") + 1
            if start >= 0:
                return json.loads(result[start:end])
        except json.JSONDecodeError:
            pass
    return []


def generate_equipment_guide(equipment_name, category):
    if _mock_mode():
        return (
            f"# {equipment_name} Operation Guide\n\n"
            f"Category: {category}\n\n"
            "1. Inspect equipment before use.\n"
            "2. Wear required PPE.\n"
            "3. Follow startup and shutdown procedures.\n"
            "4. Record readings and observations.\n"
        )

    system = "Write a clear equipment operation guide for mechanical engineering students."
    user = f"Equipment: {equipment_name}. Category: {category}."
    result = _call_claude(system, user)
    return (
        f"# {equipment_name} Operation Guide\n\n"
        f"Category: {category}\n\n"
        "Guide generation unavailable. Follow standard lab safety procedures."
    )
