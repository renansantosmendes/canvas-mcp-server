"""Tool that creates a quiz, with its questions, in a course."""

import logging
from typing import Any

from canvas_mcp.canvas.errors import CanvasError
from canvas_mcp.tools.common import post_form, report_failures, require_text

QUESTION_TYPES = {
    "multiple_choice": "multiple_choice_question",
    "true_false": "true_false_question",
    "essay": "essay_question",
}
DEFAULT_POINTS = 1.0
LOGGER = logging.getLogger(__name__)
MIN_CHOICE_ANSWERS = 2
SCHEDULE_FIELDS = ("due_at", "unlock_at", "lock_at")
DEFAULT_OPTIONS = {
    "graded": True,
    "published": False,
    "module_id": None,
    "due_at": "",
    "unlock_at": "",
    "lock_at": "",
}


@report_failures
def create_quiz(
    course_id: int,
    title: str,
    questions: list[dict[str, Any]],
    options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a quiz with its questions in a course. This changes the course.

    The quiz is a draft unless options['published'] is true, and students
    cannot see a draft. Each question is an object with these keys:

    - type: 'multiple_choice', 'true_false' or 'essay'.
    - text: the question text. HTML is allowed.
    - points: points of the question. Defaults to 1.
    - name: short name for the question bank. Optional.
    - answers: for multiple_choice, a list of at least two objects with
      'text' and 'correct'. Exactly one answer must be correct.
    - is_true: for true_false, true or false.

    Parameters: course_id is the numeric Canvas id of the course; title is the
    quiz name; questions is the list described above. options is optional and
    may contain: graded (true counts the quiz toward the grade, false makes it
    a practice quiz), published (true lets students see it), module_id (the
    quiz is added to the end of that module), due_at, unlock_at and lock_at
    (ISO 8601 dates such as '2026-12-07T23:59:00-03:00').

    Returns
    -------
    dict[str, Any]
        Summary with the quiz id, the question ids and the total points, or
        ``{"error": ...}``. When a failure happens after the quiz was created,
        the error includes the quiz id so the draft can be reviewed in Canvas.
    """
    settings = _settings(options)
    quiz_title = require_text(title, "title")
    if not questions:
        raise ValueError("questions must contain at least one question.")
    question_forms = [
        _question_form(index, question)
        for index, question in enumerate(questions, start=1)
    ]
    quiz = post_form(
        f"/api/v1/courses/{course_id}/quizzes",
        _quiz_form(quiz_title, settings),
    )
    return _add_questions(
        course_id,
        quiz["id"],
        quiz_title=quiz_title,
        questions=questions,
        question_forms=question_forms,
        settings=settings,
    )


def _settings(options: dict[str, Any] | None) -> dict[str, Any]:
    """Merge the given options with the defaults and validate them.

    Parameters
    ----------
    options : dict[str, Any] | None
        Options given by the caller, or None.

    Returns
    -------
    dict[str, Any]
        Complete options, with defaults for every missing key.

    Raises
    ------
    ValueError
        When an option name is unknown.
    """
    given = dict(options or {})
    unknown = sorted(set(given) - set(DEFAULT_OPTIONS))
    if unknown:
        raise ValueError(f"Unknown quiz options: {', '.join(unknown)}.")
    return {**DEFAULT_OPTIONS, **given}


def _quiz_form(title: str, settings: dict[str, Any]) -> list[tuple[str, str]]:
    """Build the form fields that create the quiz.

    Parameters
    ----------
    title : str
        Quiz name.
    settings : dict[str, Any]
        Complete options built by _settings.

    Returns
    -------
    list[tuple[str, str]]
        Form fields for the quiz creation request. Publication is always sent
        explicitly, so a quiz is never published by accident.
    """
    quiz_type = "assignment" if settings["graded"] else "practice_quiz"
    fields = [
        ("quiz[title]", title),
        ("quiz[quiz_type]", quiz_type),
        ("quiz[published]", _flag(settings["published"])),
    ]
    for name in SCHEDULE_FIELDS:
        value = str(settings[name] or "").strip()
        if value:
            fields.append((f"quiz[{name}]", value))
    return fields


def _add_questions(
    course_id: int,
    quiz_id: int,
    *,
    quiz_title: str,
    questions: list[dict[str, Any]],
    question_forms: list[list[tuple[str, str]]],
    settings: dict[str, Any],
) -> dict[str, Any]:
    """Create each question in the quiz and place the quiz in its module.

    Parameters
    ----------
    course_id : int
        Numeric Canvas id of the course.
    quiz_id : int
        Id of the quiz already created.
    quiz_title : str
        Quiz name, reused as the module item title.
    questions : list[dict[str, Any]]
        Question descriptions, used for the point total.
    question_forms : list[list[tuple[str, str]]]
        Validated form fields, one list per question.
    settings : dict[str, Any]
        Complete options built by _settings.

    Returns
    -------
    dict[str, Any]
        Summary of the quiz, or an error that names the quiz id.
    """
    question_ids: list[int] = []
    try:
        for form in question_forms:
            created = post_form(
                f"/api/v1/courses/{course_id}/quizzes/{quiz_id}/questions",
                form,
            )
            question_ids.append(created["id"])
        module_item_id = _place_in_module(
            course_id,
            settings["module_id"],
            quiz_id,
            quiz_title,
        )
    except CanvasError as error:
        return {
            "error": str(error),
            "quiz_id": quiz_id,
            "question_ids": question_ids,
            "note": "The quiz was created as a draft. Review it in Canvas.",
        }
    LOGGER.info(
        "Created quiz %s in course with %d questions (published=%s)",
        quiz_id,
        len(question_ids),
        settings["published"],
    )
    return {
        "quiz_id": quiz_id,
        "title": quiz_title,
        "published": settings["published"],
        "graded": settings["graded"],
        "question_ids": question_ids,
        "total_points": sum(_points(question) for question in questions),
        "module_item_id": module_item_id,
    }


def _question_form(
    index: int,
    question: dict[str, Any],
) -> list[tuple[str, str]]:
    """Validate one question and build its form fields.

    Parameters
    ----------
    index : int
        Position of the question, used in the error messages.
    question : dict[str, Any]
        Question description, as documented in create_quiz.

    Returns
    -------
    list[tuple[str, str]]
        Form fields for the question creation request.

    Raises
    ------
    ValueError
        When the question is incomplete or its answers are invalid.
    """
    kind = question.get("type")
    if kind not in QUESTION_TYPES:
        raise ValueError(
            f"Question {index}: type must be one of {sorted(QUESTION_TYPES)}."
        )
    text = str(question.get("text", "")).strip()
    if not text:
        raise ValueError(f"Question {index}: text must not be empty.")
    name = str(question.get("name") or f"Question {index}")
    fields = [
        ("question[question_name]", name),
        ("question[question_text]", text),
        ("question[question_type]", QUESTION_TYPES[kind]),
        ("question[points_possible]", str(_points(question))),
    ]
    if kind == "multiple_choice":
        fields += _choice_answers(index, question.get("answers"))
    if kind == "true_false":
        fields += _true_false_answers(index, question.get("is_true"))
    return fields


def _choice_answers(index: int, answers: Any) -> list[tuple[str, str]]:
    """Validate the answers of a multiple choice question.

    Parameters
    ----------
    index : int
        Position of the question, used in the error messages.
    answers : Any
        Answers as a list of objects with 'text' and 'correct'.

    Returns
    -------
    list[tuple[str, str]]
        Form fields for each answer and its weight.

    Raises
    ------
    ValueError
        When there are fewer than two answers, or not exactly one correct.
    """
    if not isinstance(answers, list) or len(answers) < MIN_CHOICE_ANSWERS:
        raise ValueError(
            f"Question {index}: a multiple choice question needs at least "
            f"{MIN_CHOICE_ANSWERS} answers."
        )
    correct = sum(1 for answer in answers if answer.get("correct") is True)
    if correct != 1:
        raise ValueError(
            f"Question {index}: exactly one answer must be correct, "
            f"found {correct}."
        )
    fields: list[tuple[str, str]] = []
    for answer in answers:
        answer_text = str(answer.get("text", "")).strip()
        if not answer_text:
            raise ValueError(
                f"Question {index}: answer text must not be empty."
            )
        weight = "100" if answer.get("correct") is True else "0"
        fields.append(("question[answers][][answer_text]", answer_text))
        fields.append(("question[answers][][answer_weight]", weight))
    return fields


def _true_false_answers(index: int, is_true: Any) -> list[tuple[str, str]]:
    """Build the two answers of a true or false question.

    Parameters
    ----------
    index : int
        Position of the question, used in the error messages.
    is_true : Any
        Whether the statement is true. Must be a boolean.

    Returns
    -------
    list[tuple[str, str]]
        Form fields for the 'True' and 'False' answers.

    Raises
    ------
    ValueError
        When is_true is not a boolean.
    """
    if not isinstance(is_true, bool):
        raise ValueError(f"Question {index}: is_true must be true or false.")
    return [
        ("question[answers][][answer_text]", "True"),
        ("question[answers][][answer_weight]", "100" if is_true else "0"),
        ("question[answers][][answer_text]", "False"),
        ("question[answers][][answer_weight]", "0" if is_true else "100"),
    ]


def _place_in_module(
    course_id: int,
    module_id: int | None,
    quiz_id: int,
    title: str,
) -> int | None:
    """Add the quiz to the end of a module, when a module was given.

    Parameters
    ----------
    course_id : int
        Numeric Canvas id of the course.
    module_id : int | None
        Module that receives the quiz, or None to leave modules alone.
    quiz_id : int
        Id of the quiz to add.
    title : str
        Title shown for the module item.

    Returns
    -------
    int | None
        Id of the module item, or None when no module was given.
    """
    if module_id is None:
        return None
    item = post_form(
        f"/api/v1/courses/{course_id}/modules/{module_id}/items",
        [
            ("module_item[type]", "Quiz"),
            ("module_item[content_id]", str(quiz_id)),
            ("module_item[title]", title),
        ],
    )
    return item.get("id")


def _points(question: dict[str, Any]) -> float:
    """Read the points of a question, using the default when missing.

    Parameters
    ----------
    question : dict[str, Any]
        Question description.

    Returns
    -------
    float
        Points of the question.
    """
    return float(question.get("points", DEFAULT_POINTS))


def _flag(value: bool) -> str:
    """Turn a boolean into the lowercase text that Canvas expects.

    Parameters
    ----------
    value : bool
        Flag to convert.

    Returns
    -------
    str
        ``"true"`` or ``"false"``.
    """
    return "true" if value else "false"


TOOLS = [create_quiz]
