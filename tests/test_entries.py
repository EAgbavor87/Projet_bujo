"""Tests unitaires du modèle des entrées."""

from datetime import date, datetime, time

import pytest

from bujo import (
    EmptyNameError,
    Entry,
    Event,
    InvalidDateError,
    InvalidStateTransitionError,
    Note,
    Task,
    TaskState,
)


def test_entry_is_abstract():
    with pytest.raises(TypeError):
        Entry("test")  # type: ignore[abstract]


def test_task_starts_as_todo():
    task = Task("Faire les courses", "Pain et lait")
    assert task.state is TaskState.TODO
    assert task.symbol == "•"
    assert task.log_date == date.today()


def test_ids_are_unique_even_with_same_name():
    assert Task("Ménage").id != Task("Ménage").id


def test_empty_name_is_refused():
    with pytest.raises(EmptyNameError):
        Task("   ")


def test_rename_validates_name():
    task = Task("Ancien nom")
    task.name = "Nouveau nom"
    assert task.name == "Nouveau nom"
    with pytest.raises(EmptyNameError):
        task.name = ""


def test_complete_task():
    task = Task("Rendre le projet")
    task.complete()
    assert task.state is TaskState.DONE
    assert task.symbol == "×"


def test_abandon_task():
    task = Task("Idée abandonnée")
    task.abandon()
    assert task.state is TaskState.ABANDONED


def test_cannot_complete_abandoned_task():
    task = Task("Tâche")
    task.abandon()
    with pytest.raises(InvalidStateTransitionError):
        task.complete()


def test_cannot_complete_twice():
    task = Task("Tâche")
    task.complete()
    with pytest.raises(InvalidStateTransitionError):
        task.complete()


def test_event_with_optional_time():
    event = Event("Dentiste", date(2026, 12, 20), time(14, 30))
    assert event.symbol == "○"
    assert event.event_time == time(14, 30)
    assert Event("Anniversaire", date(2026, 12, 25)).event_time is None


def test_event_invalid_date():
    with pytest.raises(InvalidDateError):
        Event("Mauvaise date", "demain")  # type: ignore[arg-type]


def test_note_symbol():
    assert Note("Idée de cadeau").symbol == "–"


def test_migrate_creates_new_task_and_marks_old_as_migrated():
    task = Task("Rendre le projet", "Version finale", date(2026, 12, 15))
    new_task = task.migrate(date(2026, 12, 16))
    assert task.state is TaskState.MIGRATED
    assert task.symbol == ">"
    assert new_task.state is TaskState.TODO
    assert new_task.log_date == date(2026, 12, 16)
    assert new_task.name == task.name
    assert new_task.description == task.description
    assert new_task.id != task.id
    assert new_task.origin_id == task.id


def test_migrate_to_earlier_or_same_date_is_refused():
    task = Task("Tâche", log_date=date(2026, 12, 15))
    with pytest.raises(InvalidDateError):
        task.migrate(date(2026, 12, 15))
    with pytest.raises(InvalidDateError):
        task.migrate(date(2026, 12, 1))
    assert task.state is TaskState.TODO  # rien n'a changé


def test_migrate_with_invalid_date_type():
    with pytest.raises(InvalidDateError):
        Task("Tâche").migrate("demain")  # type: ignore[arg-type]


def test_cannot_migrate_a_completed_task():
    task = Task("Tâche", log_date=date(2026, 12, 15))
    task.complete()
    with pytest.raises(InvalidStateTransitionError):
        task.migrate(date(2026, 12, 16))


def test_cannot_migrate_twice():
    task = Task("Tâche", log_date=date(2026, 12, 15))
    task.migrate(date(2026, 12, 16))
    with pytest.raises(InvalidStateTransitionError):
        task.migrate(date(2026, 12, 17))


def test_schedule_task():
    task = Task("Réserver les vacances", log_date=date(2026, 12, 15))
    task.schedule(date(2027, 3, 1))
    assert task.state is TaskState.SCHEDULED
    assert task.symbol == "<"
    assert task.scheduled_for == date(2027, 3, 1)


def test_schedule_in_the_past_is_refused():
    task = Task("Tâche", log_date=date(2026, 12, 15))
    with pytest.raises(InvalidDateError):
        task.schedule(date(2026, 1, 1))
    assert task.scheduled_for is None


def test_cannot_schedule_an_abandoned_task():
    task = Task("Tâche", log_date=date(2026, 12, 15))
    task.abandon()
    with pytest.raises(InvalidStateTransitionError):
        task.schedule(date(2027, 1, 1))


def test_created_at_is_recent_and_read_only():
    before = datetime.now()
    task = Task("Tâche")
    assert before <= task.created_at <= datetime.now()
    with pytest.raises(AttributeError):
        task.created_at = datetime.now()  # type: ignore[misc]


def test_repr_shows_type_and_name():
    assert repr(Task("Courses")).startswith("Task(name='Courses'")
