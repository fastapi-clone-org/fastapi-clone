from fastapi.problems import (
    DEFAULT_PROBLEM_TYPE,
    build_problem,
    http_status_title,
    json_payload_to_problem,
)


def test_http_status_title():
    assert http_status_title(404) == "Not Found"
    assert http_status_title(422) == "Unprocessable Entity"
    assert http_status_title(599) == "Error"


def test_build_problem_for_string_detail():
    body = build_problem(
        status=404,
        detail="Item not found",
        instance="/items/bar",
    )
    assert body == {
        "type": DEFAULT_PROBLEM_TYPE,
        "title": "Not Found",
        "status": 404,
        "detail": "Item not found",
        "instance": "/items/bar",
    }


def test_json_payload_to_problem_for_http_exception():
    problem = json_payload_to_problem(
        {"detail": "Item not found"},
        status=404,
        instance="/items/bar",
    )
    assert problem is not None
    assert problem["title"] == "Not Found"
    assert problem["detail"] == "Item not found"
    assert problem["instance"] == "/items/bar"
    assert problem["type"] == "about:blank"


def test_json_payload_to_problem_for_validation_errors():
    problem = json_payload_to_problem(
        {"detail": [{"loc": ["body", "name"], "msg": "Field required"}]},
        status=422,
        instance="/items/",
    )
    assert problem is not None
    assert problem["detail"] == "Request validation failed"
    assert problem["errors"][0]["loc"] == ["body", "name"]


def test_json_payload_to_problem_skips_unknown_shapes():
    assert json_payload_to_problem(["nope"], status=500, instance="/") is None
    assert (
        json_payload_to_problem(
            {
                "type": "about:blank",
                "title": "Not Found",
                "instance": "/x",
                "detail": "already",
            },
            status=404,
            instance="/x",
        )
        is None
    )
