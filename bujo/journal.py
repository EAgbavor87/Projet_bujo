"""La classe Journal : stocke les entrées et fournit les actions de base."""

from __future__ import annotations

import logging
from datetime import date, time

from bujo.entries import Entry, Event, Note, Task, TaskState
from bujo.exceptions import (
    EntryNotFoundError,
    InvalidStateTransitionError,
)

logger = logging.getLogger(__name__)


class Journal:
    """Un journal qui contient des entrées (tâches, événements, notes).

    Les entrées sont rangées dans un dictionnaire ``{identifiant: entrée}`` :
    retrouver une entrée par son identifiant est ainsi instantané, et deux
    entrées de même nom ne se mélangent jamais.
    """

    def __init__(self) -> None:
        """Crée un journal vide."""
        self._entries: dict[str, Entry] = {}

    def __len__(self) -> int:
        """Nombre total d'entrées dans le journal."""
        return len(self._entries)

    @property
    def entries(self) -> list[Entry]:
        """Copie de la liste de toutes les entrées, dans l'ordre d'ajout."""
        return list(self._entries.values())

    # --- Ajout ------------------------------------------------------------
    def add(self, entry: Entry) -> Entry:
        """Ajoute une entrée déjà construite et la renvoie."""
        self._entries[entry.id] = entry
        logger.info("Entrée ajoutée : %r", entry)
        return entry

    def add_task(
        self,
        name: str,
        description: str = "",
        log_date: date | None = None,
    ) -> Task:
        """Crée une tâche (dans le log du jour par défaut) et l'ajoute."""
        task = Task(name, description, log_date)
        self.add(task)
        return task

    def add_event(
        self,
        name: str,
        event_date: date,
        event_time: time | None = None,
        description: str = "",
        log_date: date | None = None,
    ) -> Event:
        """Crée un événement (date obligatoire, heure facultative) et l'ajoute.

        :raises InvalidDateError: si ``event_date`` n'est pas une date.
        """
        event = Event(name, event_date, event_time, description, log_date)
        self.add(event)
        return event

    def add_note(
        self,
        name: str,
        description: str = "",
        log_date: date | None = None,
    ) -> Note:
        """Crée une note (dans le log du jour par défaut) et l'ajoute."""
        note = Note(name, description, log_date)
        self.add(note)
        return note

    # --- Lecture ----------------------------------------------------------
    def get(self, entry_id: str) -> Entry:
        """Renvoie l'entrée portant cet identifiant.

        :raises EntryNotFoundError: si l'identifiant est inconnu.
        """
        try:
            return self._entries[entry_id]
        except KeyError:
            logger.error("Entrée introuvable : %s", entry_id)
            raise EntryNotFoundError(f"Aucune entrée avec l'id {entry_id!r}.") from None

    def pending_tasks(self, log_date: date | None = None) -> list[Task]:
        """Liste les tâches « à faire », dans l'ordre d'ajout.

        :param log_date: si fourni, ne garde que les tâches de ce jour.
        """
        return [
            entry
            for entry in self._entries.values()
            if isinstance(entry, Task)
            and entry.state is TaskState.TODO
            and (log_date is None or entry.log_date == log_date)
        ]

    def entries_for_day(self, log_date: date) -> list[Entry]:
        """Toutes les entrées (tous types) du Daily Log d'un jour donné."""
        return [e for e in self._entries.values() if e.log_date == log_date]

    # --- Actions ----------------------------------------------------------
    def _get_task(self, entry_id: str) -> Task:
        """Renvoie la tâche d'identifiant donné.

        :raises EntryNotFoundError: si l'identifiant est inconnu.
        :raises InvalidStateTransitionError: si l'entrée n'est pas une
            tâche (on ne peut pas, par exemple, migrer une note).
        """
        entry = self.get(entry_id)
        if not isinstance(entry, Task):
            raise InvalidStateTransitionError(
                f"{entry!r} n'est pas une tâche : action impossible."
            )
        return entry

    def complete_task(self, entry_id: str) -> None:
        """Marque une tâche comme terminée."""
        self._get_task(entry_id).complete()

    def abandon_task(self, entry_id: str) -> None:
        """Marque une tâche comme abandonnée."""
        self._get_task(entry_id).abandon()

    def migrate_task(self, entry_id: str, new_log_date: date) -> Task:
        """Migre une tâche vers une date ultérieure et renvoie la copie.

        La nouvelle tâche est ajoutée au journal à la nouvelle date.
        """
        new_task = self._get_task(entry_id).migrate(new_log_date)
        self.add(new_task)
        return new_task

    def schedule_task(self, entry_id: str, target_date: date) -> None:
        """Planifie une tâche dans le Future Log à une date ultérieure."""
        self._get_task(entry_id).schedule(target_date)

    def remove(self, entry_id: str) -> None:
        """Supprime une entrée du journal.

        :raises EntryNotFoundError: si l'identifiant est inconnu.
        """
        entry = self.get(entry_id)
        del self._entries[entry_id]
        logger.info("Entrée supprimée : %r", entry)
