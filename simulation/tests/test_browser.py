from simulation.browser import csrf_token

PAGE = '<head><meta name="csrf-token" content="abc.123"></head>'


def test_token_is_read_from_the_page():
    assert csrf_token(PAGE) == "abc.123"


def test_previous_token_is_kept_when_the_page_has_none():
    assert csrf_token("<p>no meta here</p>", previous="old") == "old"
