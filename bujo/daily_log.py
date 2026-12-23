"""Daily Log : le journal d'une journée."""

from __future__ import annotations

from datetime import date, time

from bujo.display import format_entries
from bujo.entries import Entry, Event, Note, Task
from bujo.exceptions import InvalidDateError
from bujo.journal import Journal


class DailyLog:
    """Vue d'un :class:`Journal` sur une seule journée.

    Le Daily Log ne stocke rien lui-même : il lit et écrit dans le journal,
    en utilisant toujours la date de sa journée.
    """

    def __init__(self, journal: Journal, day: date | None = None) -> None:
        """Crée le Daily Log d'un jour (aujourd'hui par défaut).

        :raises InvalidDateError: si ``day`` n'est pas une date.
        """
        if day is not None and not isinstance(day, date):
            raise InvalidDateError("Le jour d'un Daily Log doit être une date.")
        self._journal: Journal = journal
        self._day: date = day if day is not None else date.today()

    @property
    def day(self) -> date:
        """Jour de ce log."""
        return self._day

    @property
    def entries(self) -> list[Entry]:
        """Toutes les entrées du jour (tâches, événements, notes)."""
        return self._journal.entries_for_day(self._day)

    def pending_tasks(self) -> list[Task]:
        """Tâches « à faire » de ce jour."""
        return self._journal.pending_tasks(self._day)

    def add_task(self, name: str, description: str = "") -> Task:
        """Ajoute une tâche à ce jour."""
        return self._journal.add_task(name, description, self._day)

    def add_note(self, name: str, description: str = "") -> Note:
        """Ajoute une note à ce jour."""
        return self._journal.add_note(name, description, self._day)

    def add_event(
        self,
        name: str,
        event_time: time | None = None,
        description: str = "",
    ) -> Event:
        """Ajoute un événement qui a lieu ce jour-là (heure facultative)."""
        return self._journal.add_event(
            name, self._day, event_time, description, self._day
        )

    def render(self) -> str:
        """Affiche le log : un titre, puis les entrées avec leurs symboles."""
        header = f"=== Daily Log : {self._day:%d/%m/%Y} ==="
        return f"{header}\n{format_entries(self.entries)}"
