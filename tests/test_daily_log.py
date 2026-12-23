"""Tests du Daily Log."""

from datetime import date, time

import pytest

from bujo import InvalidDateError, Journal
from bujo.daily_log import DailyLog

DAY = date(2026, 12, 21)


@pytest.fixture
def journal() -> Journal:
    """Un journal vide."""
    return Journal()


def test_default_day_is_today(journal):
    assert DailyLog(journal).day == date.today()


def test_invalid_day_is_refused(journal):
    with pytest.raises(InvalidDateError):
        DailyLog(journal, "demain")  # type: ignore[arg-type]


def test_entries_are_added_to_this_day(journal):
    log = DailyLog(journal, DAY)
    task = log.add_task("Courses", "Pain")
    note = log.add_note("Idée de cadeau")
    event = log.add_event("Dentiste", time(14, 30))
    assert log.entries == [task, note, event]
    assert all(entry.log_date == DAY for entry in log.entries)
    assert event.event_date == DAY
    assert event.event_time == time(14, 30)


def test_log_only_shows_its_own_day(journal):
    other = DailyLog(journal, date(2026, 12, 22))
    other.add_task("Demain")
    log = DailyLog(journal, DAY)
    task = log.add_task("Aujourd'hui")
    assert log.entries == [task]


def test_pending_tasks_exclude_finished_ones(journal):
    log = DailyLog(journal, DAY)
    todo = log.add_task("À faire")
    done = log.add_task("Fait")
    journal.complete_task(done.id)
    assert log.pending_tasks() == [todo]


def test_render_empty_log(journal):
    log = DailyLog(journal, DAY)
    assert log.render() == "=== Daily Log : 21/12/2026 ===\n(aucune entrée)"


def test_render_with_symbols(journal):
    log = DailyLog(journal, DAY)
    log.add_task("Courses")
    log.add_note("Idée")
    log.add_event("Dentiste", time(9, 0))
    assert log.render() == (
        "=== Daily Log : 21/12/2026 ===\n"
        "• Courses\n"
        "– Idée\n"
        "○ Dentiste (21/12/2026 09:00)"
    )
