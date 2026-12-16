"""Tests de l'affichage avec les symboles du rapid logging."""

from datetime import date, time

from bujo import Event, Note, Task
from bujo.display import SYMBOLS_KEY, format_entries, format_entry, legend


def test_format_todo_task():
    assert format_entry(Task("Courses")) == "• Courses"


def test_format_completed_task():
    task = Task("Courses")
    task.complete()
    assert format_entry(task) == "× Courses"


def test_format_abandoned_task_is_struck_through():
    task = Task("Ab")
    task.abandon()
    assert format_entry(task) == "~ A\u0336b\u0336"


def test_format_event_with_and_without_time():
    with_time = Event("Dentiste", date(2026, 12, 20), time(14, 30))
    without_time = Event("Anniversaire", date(2026, 12, 25))
    assert format_entry(with_time) == "○ Dentiste (20/12/2026 14:30)"
    assert format_entry(without_time) == "○ Anniversaire (25/12/2026)"


def test_format_note():
    assert format_entry(Note("Idée")) == "– Idée"


def test_format_entries_empty_and_filled():
    assert format_entries([]) == "(aucune entrée)"
    assert format_entries([Task("A"), Note("B")]) == "• A\n– B"


def test_legend_lists_every_symbol():
    text = legend()
    assert all(symbol in text for symbol in SYMBOLS_KEY)
