import pytest

from app.llm import _parse_llm_output
from app.parser import _strip_markdown


def test_strip_plain_json():
    raw = '{"verdict":"needs_investigation","reasoning":"x"}'
    assert _strip_markdown(raw) == raw


def test_strip_markdown_fence():
    raw = '```json\n{"verdict":"needs_investigation","reasoning":"x"}\n```'
    assert _strip_markdown(raw) == '{"verdict":"needs_investigation","reasoning":"x"}'


def test_parse_valid_json():
    verdict = _parse_llm_output(
        '{"verdict":"likely_false_positive","reasoning":"history"}'
    )
    assert verdict.verdict == "likely_false_positive"


def test_parse_rejects_garbage():
    with pytest.raises(Exception):
        _parse_llm_output("not json")


def test_parse_rejects_bad_schema():
    with pytest.raises(Exception):
        _parse_llm_output('{"verdict":"bogus","reasoning":"x"}')
