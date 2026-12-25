from decimal import Decimal
from pathlib import Path

import pytest

from files_lab import enrich_heroes, read_grades

BASE = Path(__file__).parent
REFERENCE_UNWEIGHTED_BANDS = [(90, "A"), (80, "B"), (70, "C"), (60, "D"), (0, "F")]


@pytest.fixture(scope="module")
def grades():
    return read_grades(BASE / "grades.csv")


@pytest.mark.parametrize("name, expected", [
    ("Участник 01", "72.4"),
    ("Участник 02", "75.8"),
    ("Участник 04", "38.6"),
])
def test_csv_mean(grades, name, expected):
    assert dict(grades[0])[name] == Decimal(expected)


def test_source_has_valid_numeric_scores(grades):
    assert grades[1] == [], "CSV содержит некорректные поля оценивания"


@pytest.mark.parametrize("name, original_grade", [
    ("Участник 01", "D-"),
    ("Участник 02", "D+"),
    ("Участник 04", "B-"),
])
def test_recorded_letter_matches_unweighted_reference(grades, name, original_grade):
    score = dict(grades[0])[name]
    actual_band = next(letter for minimum, letter in REFERENCE_UNWEIGHTED_BANDS if score >= minimum)
    assert actual_band == original_grade[0], (
        f"{name}: среднее {score}/100, контрольная шкала {actual_band}, в CSV {original_grade}"
    )


def test_heroes_sorted_and_original_is_preserved(tmp_path):
    import json
    source = BASE / "SuperHero.json"
    original_bytes = source.read_bytes()
    target = tmp_path / "superhero_new.json"
    data = enrich_heroes(source, target)
    names = [hero["name"] for hero in data["members"]]
    ages = [hero["age"] for hero in data["members"]]
    assert len(names) == len(set(names)) == 5
    assert ages == [24, 29, 39, 57, 1000000]
    assert all(name in names for name in ("Aurora Relay", "Atlas Ember", "Eternal Flame"))
    assert json.loads(target.read_text(encoding="utf-8")) == data
    assert source.read_bytes() == original_bytes
