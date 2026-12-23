"""Tests du Monthly Log (et de Journal.entries)."""

from datetime import date, time

import pytest

from bujo import InvalidDateError, Journal
from bujo.monthly_log import MonthlyLog


@pytest.fixture
def journal() -> Journal:
    """Un journal vide."""
    return Journal()


def test_journal_entries_returns_a_copy(journal):
    task = journal.add_task("Tâche")
    entries = journal.entries
    assert entries == [task]
    entries.clear()
    assert len(journal) == 1


@pytest.mark.parametrize(
    ("year", "month"), [(2026, 0), (2026, 13), (0, 5), ("2026", 5), (2026, "5")]
)
def test_invalid_month_is_refused(journal, year, month):
    with pytest.raises(InvalidDateError):
        MonthlyLog(journal, year, month)  # type: ignore[arg-type]


def test_month_name(journal):
    log = MonthlyLog(journal, 2026, 12)
    assert log.name == "décembre 2026"
    assert (log.year, log.month) == (2026, 12)


def test_tasks_of_the_month_only(journal):
    in_month = journal.add_task("Décembre", log_date=date(2026, 12, 3))
    journal.add_task("Janvier", log_date=date(2027, 1, 3))
    journal.add_task("Décembre l'an dernier", log_date=date(2025, 12, 3))
    log = MonthlyLog(journal, 2026, 12)
    assert log.tasks == [in_month]


def test_pending_tasks_exclude_finished_ones(journal):
    todo = journal.add_task("À faire", log_date=date(2026, 12, 3))
    done = journal.add_task("Fait", log_date=date(2026, 12, 4))
    journal.complete_task(done.id)
    assert MonthlyLog(journal, 2026, 12).pending_tasks() == [todo]


def test_calendar_is_sorted_by_date_then_time(journal):
    late = journal.add_event("Soir", date(2026, 12, 20), time(20, 0))
    early = journal.add_event("Matin", date(2026, 12, 20), time(8, 0))
    no_time = journal.add_event("Sans heure", date(2026, 12, 5))
    journal.add_event("Autre mois", date(2027, 1, 5))
    log = MonthlyLog(journal, 2026, 12)
    assert log.calendar == [no_time, early, late]


def test_render_empty_log(journal):
    text = MonthlyLog(journal, 2026, 12).render()
    assert text == (
        "=== Monthly Log : décembre 2026 ===\n"
        "\n"
        "Calendrier :\n"
        "  (aucun événement)\n"
        "\n"
        "Tâches du mois :\n"
        "(aucune entrée)"
    )


def test_render_with_events_and_tasks(journal):
    journal.add_event("Dentiste", date(2026, 12, 20), time(14, 30))
    journal.add_event("Anniversaire", date(2026, 12, 5))
    journal.add_task("Courses", log_date=date(2026, 12, 3))
    assert MonthlyLog(journal, 2026, 12).render() == (
        "=== Monthly Log : décembre 2026 ===\n"
        "\n"
        "Calendrier :\n"
        "   5  ○ Anniversaire\n"
        "  20  ○ Dentiste (14:30)\n"
        "\n"
        "Tâches du mois :\n"
        "• Courses"
    )
