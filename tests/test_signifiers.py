"""Tests des signifiants (priorité, idée)."""

from datetime import date

import pytest

from bujo import Event, Note, Signifier, Task
from bujo.display import format_entry, legend


def test_new_entry_has_no_signifier():
    assert Task("Courses").signifiers == frozenset()


def test_add_priority_and_idea():
    note = Note("Projet")
    note.add_signifier(Signifier.PRIORITY)
    note.add_signifier(Signifier.IDEA)
    assert note.signifiers == {Signifier.PRIORITY, Signifier.IDEA}


def test_adding_twice_does_not_duplicate():
    task = Task("Courses")
    task.add_signifier(Signifier.PRIORITY)
    task.add_signifier(Signifier.PRIORITY)
    assert len(task.signifiers) == 1


def test_remove_signifier_and_remove_absent_one():
    task = Task("Courses")
    task.add_signifier(Signifier.IDEA)
    task.remove_signifier(Signifier.IDEA)
    task.remove_signifier(Signifier.IDEA)  # sans effet, sans erreur
    assert task.signifiers == frozenset()


def test_invalid_signifier_is_refused():
    with pytest.raises(TypeError):
        Task("Courses").add_signifier("*")  # type: ignore[arg-type]


def test_signifiers_cannot_be_modified_from_outside():
    task = Task("Courses")
    with pytest.raises(AttributeError):
        task.signifiers.add(Signifier.PRIORITY)  # type: ignore[attr-defined]


def test_migrated_task_keeps_signifiers_independently():
    task = Task("Rendre le projet", log_date=date(2026, 12, 15))
    task.add_signifier(Signifier.PRIORITY)
    new_task = task.migrate(date(2026, 12, 16))
    assert new_task.signifiers == {Signifier.PRIORITY}
    new_task.add_signifier(Signifier.IDEA)
    assert task.signifiers == {Signifier.PRIORITY}


def test_display_with_signifiers():
    task = Task("Courses")
    assert format_entry(task) == "• Courses"
    task.add_signifier(Signifier.PRIORITY)
    assert format_entry(task) == "* • Courses"
    task.add_signifier(Signifier.IDEA)
    assert format_entry(task) == "*! • Courses"


def test_display_signifier_on_event():
    event = Event("Dentiste", date(2026, 12, 20))
    event.add_signifier(Signifier.PRIORITY)
    assert format_entry(event) == "* ○ Dentiste (20/12/2026)"


def test_legend_mentions_signifiers():
    text = legend()
    assert "priorité" in text and "idée" in text
