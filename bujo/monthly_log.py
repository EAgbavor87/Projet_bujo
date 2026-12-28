"""Monthly Log : le calendrier et la liste de tâches d'un mois."""

from __future__ import annotations

import logging
from datetime import date, time

from bujo.display import format_entries
from bujo.entries import Event, Task, TaskState
from bujo.exceptions import InvalidDateError
from bujo.journal import Journal

logger = logging.getLogger(__name__)

MONTH_NAMES: tuple[str, ...] = (
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
)


class MonthlyLog:
    """Vue d'un :class:`Journal` sur un mois donné.

    Comme le Daily Log, il ne stocke rien : il filtre les entrées du
    journal pour présenter le calendrier (événements) et les tâches du mois.
    """

    def __init__(self, journal: Journal, year: int, month: int) -> None:
        """Crée le Monthly Log d'un mois.

        :raises InvalidDateError: si l'année ou le mois est invalide.
        """
        valid = (
            isinstance(year, int)
            and isinstance(month, int)
            and 1 <= year <= 9999
            and 1 <= month <= 12
        )
        if not valid:
            raise InvalidDateError(f"Mois invalide : {month}/{year}.")
        self._journal: Journal = journal
        self._year: int = year
        self._month: int = month

    @property
    def year(self) -> int:
        """Année du log."""
        return self._year

    @property
    def month(self) -> int:
        """Numéro du mois (1 à 12)."""
        return self._month

    @property
    def name(self) -> str:
        """Nom lisible du mois, par exemple « décembre 2026 »."""
        return f"{MONTH_NAMES[self._month - 1]} {self._year}"

    def _in_month(self, day: date) -> bool:
        """Indique si une date appartient à ce mois."""
        return day.year == self._year and day.month == self._month

    @property
    def tasks(self) -> list[Task]:
        """Toutes les tâches dont le log appartient à ce mois."""
        return [
            entry
            for entry in self._journal.entries
            if isinstance(entry, Task) and self._in_month(entry.log_date)
        ]

    def pending_tasks(self) -> list[Task]:
        """Tâches « à faire » de ce mois."""
        return [task for task in self.tasks if task.state is TaskState.TODO]

    @property
    def calendar(self) -> list[Event]:
        """Événements du mois, triés par date puis par heure."""
        events = [
            entry
            for entry in self._journal.entries
            if isinstance(entry, Event) and self._in_month(entry.event_date)
        ]
        return sorted(
            events, key=lambda e: (e.event_date, e.event_time or time.min)
        )

    def migrate_pending(self) -> list[Task]:
        """Migre les tâches non terminées vers le 1er du mois suivant.

        :returns: les nouvelles tâches créées.
        :raises InvalidDateError: s'il n'existe pas de mois suivant.
        """
        if self._month == 12:
            year, month = self._year + 1, 1
        else:
            year, month = self._year, self._month + 1
        try:
            target = date(year, month, 1)
        except ValueError:
            raise InvalidDateError("Il n'y a pas de mois suivant.") from None
        migrated = [
            self._journal.migrate_task(task.id, target)
            for task in self.pending_tasks()
        ]
        logger.info(
            "Migration de %d tâche(s) de %s vers le %s",
            len(migrated),
            self.name,
            target,
        )
        return migrated

    def render(self) -> str:
        """Affiche le log : le calendrier du mois, puis ses tâches."""
        lines = [f"=== Monthly Log : {self.name} ===", "", "Calendrier :"]
        events = self.calendar
        if not events:
            lines.append("  (aucun événement)")
        for event in events:
            line = f"  {event.event_date.day:>2}  {event.symbol} {event.name}"
            if event.event_time is not None:
                line += f" ({event.event_time:%H:%M})"
            lines.append(line)
        lines += ["", "Tâches du mois :", format_entries(self.tasks)]
        return "\n".join(lines)
    