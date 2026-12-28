"""Tests de la migration des tâches d'un log vers le suivant."""

from datetime import date, time

import pytest

from bujo import InvalidDateError, Journal, Signifier, TaskState
from bujo.daily_log import DailyLog
from bujo.monthly_log import MonthlyLog

DAY = date(2026, 12, 21)


@pytest.fixture
def journal() -> Journal:
    """Un journal vide."""
    return Journal()


def test_daily_migration_goes_to_next_day_by_default(journal):
    log = DailyLog(journal, DAY)
    task = log.add_task("Rendre le projet", "Version finale")
    new_tasks = log.migrate_pending()
    assert len(new_tasks) == 1
    new_task = new_tasks[0]
    assert task.state is TaskState.MIGRATED
    assert new_task.log_date == date(2026, 12, 22)
    assert new_task.name == "Rendre le projet"
    assert new_task.origin_id == task.id
    assert log.pending_tasks() == []
    assert DailyLog(journal, date(2026, 12, 22)).pending_tasks() == [new_task]


def test_daily_migration_ignores_finished_tasks_notes_and_events(journal):
    log = DailyLog(journal, DAY)
    done = log.add_task("Fait")
    log.add_task("Pas fait")
    note = log.add_note("Note")
    event = log.add_event("Rendez-vous", time(10, 0))
    journal.complete_task(done.id)
    new_tasks = log.migrate_pending()
    assert [t.name for t in new_tasks] == ["Pas fait"]
    assert done.state is TaskState.DONE
    assert note in log.entries and event in log.entries


def test_daily_migration_to_a_chosen_day(journal):
    log = DailyLog(journal, DAY)
    log.add_task("Plus tard")
    (new_task,) = log.migrate_pending(date(2026, 12, 28))
    assert new_task.log_date == date(2026, 12, 28)


def test_daily_migration_keeps_signifiers(journal):
    log = DailyLog(journal, DAY)
    task = log.add_task("Important")
    task.add_signifier(Signifier.PRIORITY)
    (new_task,) = log.migrate_pending()
    assert new_task.signifiers == {Signifier.PRIORITY}


def test_daily_migration_of_empty_log(journal):
    assert DailyLog(journal, DAY).migrate_pending() == []


@pytest.mark.parametrize("target", [DAY, date(2026, 12, 1), "demain"])
def test_daily_migration_with_invalid_target_is_refused(journal, target):
    log = DailyLog(journal, DAY)
    task = log.add_task("Tâche")
    with pytest.raises(InvalidDateError):
        log.migrate_pending(target)  # type: ignore[arg-type]
    assert task.state is TaskState.TODO  # rien n'a été migré


def test_task_can_keep_migrating_day_after_day(journal):
    first = DailyLog(journal, DAY)
    first.add_task("Toujours pas fait")
    (second_task,) = first.migrate_pending()
    (third_task,) = DailyLog(journal, date(2026, 12, 22)).migrate_pending()
    assert second_task.state is TaskState.MIGRATED
    assert third_task.log_date == date(2026, 12, 23)
    assert third_task.origin_id == second_task.id


def test_monthly_migration_goes_to_first_day_of_next_month(journal):
    todo = journal.add_task("À faire", log_date=date(2026, 6, 10))
    done = journal.add_task("Fait", log_date=date(2026, 6, 12))
    journal.complete_task(done.id)
    (new_task,) = MonthlyLog(journal, 2026, 6).migrate_pending()
    assert todo.state is TaskState.MIGRATED
    assert new_task.log_date == date(2026, 7, 1)
    assert MonthlyLog(journal, 2026, 6).pending_tasks() == []
    assert MonthlyLog(journal, 2026, 7).pending_tasks() == [new_task]


def test_monthly_migration_from_december_goes_to_january(journal):
    journal.add_task("Résolution", log_date=date(2026, 12, 30))
    (new_task,) = MonthlyLog(journal, 2026, 12).migrate_pending()
    assert new_task.log_date == date(2027, 1, 1)


def test_monthly_migration_of_empty_month(journal):
    assert MonthlyLog(journal, 2026, 6).migrate_pending() == []


def test_monthly_migration_after_last_supported_month_is_refused(journal):
    with pytest.raises(InvalidDateError):
        MonthlyLog(journal, 9999, 12).migrate_pending()



