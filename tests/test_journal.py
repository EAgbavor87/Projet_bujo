"""Tests unitaires de la classe Journal."""

from datetime import date, timedelta

import pytest

from bujo import (
    EmptyNameError,
    EntryNotFoundError,
    InvalidStateTransitionError,
    Journal,
    Note,
    TaskState,
)


@pytest.fixture
def journal() -> Journal:
    """Un journal vide, recréé pour chaque test."""
    return Journal()


def test_new_journal_is_empty(journal):
    assert len(journal) == 0
    assert journal.pending_tasks() == []


def test_add_task(journal):
    task = journal.add_task("Courses", "Pain et lait")
    assert len(journal) == 1
    assert journal.get(task.id) is task


def test_add_task_with_empty_name_is_refused(journal):
    with pytest.raises(EmptyNameError):
        journal.add_task("")
    assert len(journal) == 0


def test_same_name_tasks_coexist(journal):
    first = journal.add_task("Ménage")
    second = journal.add_task("Ménage")
    assert first.id != second.id
    assert len(journal) == 2


def test_get_unknown_id(journal):
    with pytest.raises(EntryNotFoundError):
        journal.get("inconnu")


def test_complete_task_removes_it_from_pending(journal):
    task = journal.add_task("Rendre le projet")
    journal.complete_task(task.id)
    assert task.state is TaskState.DONE
    assert journal.pending_tasks() == []


def test_complete_unknown_task(journal):
    with pytest.raises(EntryNotFoundError):
        journal.complete_task("inconnu")


def test_complete_a_note_is_refused(journal):
    note = journal.add(Note("Idée"))
    with pytest.raises(InvalidStateTransitionError):
        journal.complete_task(note.id)


def test_remove_task(journal):
    task = journal.add_task("À supprimer")
    journal.remove(task.id)
    assert len(journal) == 0
    with pytest.raises(EntryNotFoundError):
        journal.get(task.id)


def test_remove_unknown_task(journal):
    with pytest.raises(EntryNotFoundError):
        journal.remove("inconnu")


def test_pending_tasks_ignores_notes_and_finished_tasks(journal):
    todo = journal.add_task("Reste à faire")
    done = journal.add_task("Fini")
    journal.add(Note("Une note"))
    journal.complete_task(done.id)
    assert journal.pending_tasks() == [todo]


def test_pending_tasks_filtered_by_day(journal):
    today = date.today()
    tomorrow = today + timedelta(days=1)
    task_today = journal.add_task("Aujourd'hui")
    journal.add_task("Demain", log_date=tomorrow)
    assert journal.pending_tasks(today) == [task_today]


def test_migrate_task_adds_copy_to_new_day(journal):
    today = date.today()
    tomorrow = today + timedelta(days=1)
    task = journal.add_task("Rendre le projet")
    new_task = journal.migrate_task(task.id, tomorrow)
    assert task.state is TaskState.MIGRATED
    assert len(journal) == 2
    assert journal.pending_tasks(today) == []
    assert journal.pending_tasks(tomorrow) == [new_task]


def test_migrate_a_note_is_refused(journal):
    note = journal.add(Note("Idée"))
    with pytest.raises(InvalidStateTransitionError):
        journal.migrate_task(note.id, date.today() + timedelta(days=1))


def test_migrate_unknown_task(journal):
    with pytest.raises(EntryNotFoundError):
        journal.migrate_task("inconnu", date.today() + timedelta(days=1))


def test_schedule_task(journal):
    task = journal.add_task("Plus tard")
    journal.schedule_task(task.id, date.today() + timedelta(days=60))
    assert task.state is TaskState.SCHEDULED
    assert journal.pending_tasks() == []


def test_abandon_task(journal):
    task = journal.add_task("Sans objet")
    journal.abandon_task(task.id)
    assert task.state is TaskState.ABANDONED


def test_entries_for_day_returns_all_types(journal):
    task = journal.add_task("Tâche")
    note = journal.add(Note("Note"))
    journal.add_task("Demain", log_date=date.today() + timedelta(days=1))
    assert journal.entries_for_day(date.today()) == [task, note]
