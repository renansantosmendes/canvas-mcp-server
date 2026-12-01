"""Tests for the create_quiz tool."""

from urllib.parse import parse_qsl

import httpx

from canvas_mcp.tools.quizzes import create_quiz

COURSE = 271855
QUIZ_PATH = f"/api/v1/courses/{COURSE}/quizzes"
QUESTION_PATH = f"/api/v1/courses/{COURSE}/quizzes/700/questions"
ITEM_PATH = f"/api/v1/courses/{COURSE}/modules/900/items"

MULTIPLE_CHOICE = {
    "type": "multiple_choice",
    "text": "What does LangChain build?",
    "points": 3,
    "answers": [
        {"text": "Applications with LLMs", "correct": True},
        {"text": "Operating systems", "correct": False},
    ],
}
TRUE_FALSE = {
    "type": "true_false",
    "text": "Runnables can be piped.",
    "points": 2,
    "is_true": True,
}
ESSAY = {"type": "essay", "text": "Explain a Runnable.", "points": 5}
ONE = {"text": "a", "correct": True}
TWO = {"text": "b", "correct": True}


class FakeCanvas:
    """Record the POST requests and answer them like Canvas does."""

    def __init__(self, fail_question_number=None):
        """Start with no requests recorded.

        Parameters
        ----------
        fail_question_number : int | None
            Question created with this number answers with HTTP 500.
        """
        self.requests = []
        self.fail_question_number = fail_question_number
        self.question_count = 0

    def __call__(self, request):
        """Answer one request.

        Parameters
        ----------
        request : httpx.Request
            Request sent by the tool.

        Returns
        -------
        httpx.Response
            Canvas-like response for the request.
        """
        body = parse_qsl(request.content.decode(), keep_blank_values=True)
        self.requests.append((request.url.path, body))
        if request.url.path == QUIZ_PATH:
            return httpx.Response(200, json={"id": 700})
        if request.url.path == QUESTION_PATH:
            self.question_count += 1
            if self.question_count == self.fail_question_number:
                return httpx.Response(500, text="boom")
            return httpx.Response(200, json={"id": 800 + self.question_count})
        if request.url.path == ITEM_PATH:
            return httpx.Response(200, json={"id": 950})
        return httpx.Response(404, json={})

    def quiz_fields(self):
        """Return the fields sent when the quiz was created.

        Returns
        -------
        list[tuple[str, str]]
            Name and value pairs of the quiz creation request.
        """
        return next(body for path, body in self.requests if path == QUIZ_PATH)

    def question_bodies(self):
        """Return the fields of each question creation request.

        Returns
        -------
        list[list[tuple[str, str]]]
            One list of pairs per question, in the order they were sent.
        """
        return [body for path, body in self.requests if path == QUESTION_PATH]


def test_quiz_is_a_graded_draft_by_default(use_canvas):
    """Without options the quiz is graded and not published."""
    fake = FakeCanvas()
    use_canvas(fake)

    result = create_quiz(COURSE, "Quiz 01", [ESSAY])

    fields = dict(fake.quiz_fields())
    assert fields["quiz[quiz_type]"] == "assignment"
    assert fields["quiz[published]"] == "false"
    assert result["quiz_id"] == 700
    assert result["published"] is False
    assert result["graded"] is True


def test_practice_quiz_with_schedule_and_publication(use_canvas):
    """Options set the quiz type, the publication and the dates."""
    fake = FakeCanvas()
    use_canvas(fake)

    create_quiz(
        COURSE,
        "Practice",
        [ESSAY],
        {
            "graded": False,
            "published": True,
            "due_at": "2026-12-07T23:59:00-03:00",
            "lock_at": "2026-12-08T23:59:00-03:00",
        },
    )

    fields = dict(fake.quiz_fields())
    assert fields["quiz[quiz_type]"] == "practice_quiz"
    assert fields["quiz[published]"] == "true"
    assert fields["quiz[due_at]"] == "2026-12-07T23:59:00-03:00"
    assert fields["quiz[lock_at]"] == "2026-12-08T23:59:00-03:00"
    assert "quiz[unlock_at]" not in fields


def test_multiple_choice_answers_keep_order_and_weights(use_canvas):
    """Each answer is sent in order, with weight 100 for the correct one."""
    fake = FakeCanvas()
    use_canvas(fake)

    create_quiz(COURSE, "Quiz", [MULTIPLE_CHOICE])

    body = fake.question_bodies()[0]
    assert ("question[question_type]", "multiple_choice_question") in body
    assert ("question[points_possible]", "3.0") in body
    answers = [
        pair for pair in body if pair[0].startswith("question[answers]")
    ]
    assert answers == [
        ("question[answers][][answer_text]", "Applications with LLMs"),
        ("question[answers][][answer_weight]", "100"),
        ("question[answers][][answer_text]", "Operating systems"),
        ("question[answers][][answer_weight]", "0"),
    ]


def test_true_false_question_sets_the_right_weights(use_canvas):
    """A true statement weights True at 100 and False at 0."""
    fake = FakeCanvas()
    use_canvas(fake)

    create_quiz(COURSE, "Quiz", [TRUE_FALSE])

    body = fake.question_bodies()[0]
    assert ("question[question_type]", "true_false_question") in body
    assert body[-4:] == [
        ("question[answers][][answer_text]", "True"),
        ("question[answers][][answer_weight]", "100"),
        ("question[answers][][answer_text]", "False"),
        ("question[answers][][answer_weight]", "0"),
    ]


def test_essay_question_has_no_answers(use_canvas):
    """An essay question is sent without answers."""
    fake = FakeCanvas()
    use_canvas(fake)

    create_quiz(COURSE, "Quiz", [ESSAY])

    body = fake.question_bodies()[0]
    assert ("question[question_type]", "essay_question") in body
    assert not [pair for pair in body if "answer" in pair[0]]


def test_quiz_is_added_to_the_module_when_given(use_canvas):
    """A module id adds the quiz as a Quiz item of that module."""
    fake = FakeCanvas()
    use_canvas(fake)

    result = create_quiz(COURSE, "Quiz 01", [ESSAY], {"module_id": 900})

    item = next(body for path, body in fake.requests if path == ITEM_PATH)
    assert ("module_item[type]", "Quiz") in item
    assert ("module_item[content_id]", "700") in item
    assert result["module_item_id"] == 950


def test_total_points_add_up_every_question(use_canvas):
    """The summary reports the sum of the points."""
    use_canvas(FakeCanvas())

    result = create_quiz(COURSE, "Quiz", [MULTIPLE_CHOICE, TRUE_FALSE, ESSAY])

    assert result["total_points"] == 10
    assert len(result["question_ids"]) == 3


def test_invalid_input_is_refused_before_any_request(use_canvas):
    """Validation errors are reported and Canvas is never called."""
    fake = FakeCanvas()
    use_canvas(fake)
    cases = [
        ("Quiz", [], None),
        ("   ", [ESSAY], None),
        ("Quiz", [{"type": "fill_blank", "text": "x"}], None),
        (
            "Quiz",
            [{"type": "multiple_choice", "text": "x", "answers": [ONE]}],
            None,
        ),
        (
            "Quiz",
            [{"type": "multiple_choice", "text": "x", "answers": [ONE, TWO]}],
            None,
        ),
        ("Quiz", [{"type": "true_false", "text": "x"}], None),
        ("Quiz", [ESSAY], {"publish": True}),
    ]

    for title, questions, options in cases:
        result = create_quiz(COURSE, title, questions, options)
        assert "error" in result

    assert not fake.requests


def test_failure_after_creation_names_the_quiz(use_canvas):
    """If a question fails, the error includes the quiz id to review."""
    fake = FakeCanvas(fail_question_number=2)
    use_canvas(fake)

    result = create_quiz(COURSE, "Quiz", [ESSAY, TRUE_FALSE, MULTIPLE_CHOICE])

    assert "error" in result
    assert result["quiz_id"] == 700
    assert result["question_ids"] == [801]
    assert "draft" in result["note"]
