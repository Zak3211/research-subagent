import copy
import json
from pathlib import Path

import pytest

jsonschema = pytest.importorskip("jsonschema")

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = json.loads((ROOT / "schemas" / "output.schema.json").read_text())
INPUT = json.loads((ROOT / "schemas" / "input.schema.json").read_text())
VALID = json.loads((ROOT / "tests" / "fixtures" / "output_valid.json").read_text())


def errors(schema, doc):
    return list(jsonschema.Draft202012Validator(schema).iter_errors(doc))


def test_schemas_are_valid_json_schema():
    jsonschema.Draft202012Validator.check_schema(OUTPUT)
    jsonschema.Draft202012Validator.check_schema(INPUT)


def test_valid_output_passes():
    # The fixture's excerpt contains ": " and " #", which broke the old YAML format.
    assert errors(OUTPUT, VALID) == []


def test_direct_claim_without_source_fails():
    doc = copy.deepcopy(VALID)
    doc["claims"][0]["sources"] = []
    assert errors(OUTPUT, doc)


@pytest.mark.parametrize("field", ["proposed_subquestions", "gaps", "budget_used"])
def test_required_fields_enforced(field):
    doc = copy.deepcopy(VALID)
    del doc[field]
    assert errors(OUTPUT, doc)


def test_unknown_field_rejected():
    doc = copy.deepcopy(VALID)
    doc["notes"] = "x"
    assert errors(OUTPUT, doc)


@pytest.mark.parametrize(
    "request_doc, ok",
    [
        ({"question": "q"}, True),
        ({"question": "q", "remaining_depth": 2, "budget": {"max_agents": 20}}, True),
        ({"question": "q", "remaining_depth": 3}, False),
        ({"question": "q", "remaining_depth": 0}, False),
        ({"purpose": "p"}, False),
    ],
)
def test_input_schema(request_doc, ok):
    assert (errors(INPUT, request_doc) == []) is ok
