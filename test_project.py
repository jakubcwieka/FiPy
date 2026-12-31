import polars as pl
from project import fuzzy_match, get_multiple_candidates, choose_candidate
from unittest.mock import patch #to simulate user giving input in choose_candidate


def test_fuzzy_match():
    data = pl.DataFrame({
        "ID": [1],
        "Amount": [-10.0],
    })
    
    result = fuzzy_match(data)
    
    assert result == {
        "ID": "ID",
        "Amount": "Kwota",
    }


def test_get_multiple_candidates():
    matches = {
        "a": "ID",
        "b": "ID",
        "c": "Data",
    }
    
    multiple, single = get_multiple_candidates(matches)
    
    assert multiple == {"ID": ["a", "b"]}
    assert single == {"Data": "c"}

def test_choose_candidate():
    candidates = {"ID": ["a", "b"]}

    # make a temporary input of "2"
    with patch("builtins.input", return_value="2"):
        result = choose_candidate(candidates)

    assert result == {"ID": "b"}