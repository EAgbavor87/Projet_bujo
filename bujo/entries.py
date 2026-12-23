"""Modèle objet des entrées du journal : tâches, événements et notes."""

from __future__ import annotations

import logging
import uuid
from abc import ABC, abstractmethod
from datetime import date, datetime, time
from enum import Enum

from bujo.exceptions import (
    EmptyNameError,
    InvalidDateError,
    InvalidStateTransitionError,
)

logger = logging.getLogger(__name__)


class TaskState(Enum):
    """États possibles d'une tâche, avec le symbole du rapid logging."""

    TODO = "•"
    DONE = "×"
    MIGRATED = ">"
    SCHEDULED = "<"
    ABANDONED = "~"


class Signifier(Enum):
    """Signifiants : des marques placées devant le symbole d'une entrée."""

    PRIORITY = "*"
    IDEA = "!"


# Table des transitions autorisées : état actuel -> états atteignables.
# Une tâche "à faire" peut aller partout ; les autres états sont finaux.
# (En Bullet Journal, migrer crée une *nouvelle* tâche à la nouvelle date,
# l'ancienne reste marquée « migrée » et ne bouge plus.)
ALLOWED_TRANSITIONS: dict[TaskState, set[TaskState]] = {
    TaskState.TODO: {
        TaskState.DONE,
        TaskState.MIGRATED,
        TaskState.SCHEDULED,
        TaskState.ABANDONED,
    },
    TaskState.DONE: set(),
    TaskState.MIGRATED: set(),
    TaskState.SCHEDULED: set(),
    TaskState.ABANDONED: set(),
}


class Entry(ABC):
    """Classe de base abstraite d'une entrée du journal.

    On ne peut pas l'instancier directement : il faut créer une
    :class:`Task`, un :class:`Event` ou une :class:`Note`.
    """

    def __init__(
        self,
        name: str,
        description: str = "",
        log_date: date | None = None,
    ) -> None:
        """Crée une entrée.

        :param name: nom de l'entrée (ne doit pas être vide).
        :param description: description libre.
        :param log_date: date du log auquel l'entrée appartient
            (aujourd'hui par défaut).
        :raises EmptyNameError: si le nom est vide.
        """
        self._id: str = str(uuid.uuid4())
        self._name: str = self._validate_name(name)
        self.description: str = description
        self._created_at: datetime = datetime.now()
        self._log_date: date = log_date if log_date is not None else date.today()
        self._signifiers: set[Signifier] = set()
        logger.debug("Entrée créée : %s (%s)", self._name, self._id)

    @staticmethod
    def _validate_name(name: str) -> str:
        """Nettoie le nom et refuse les noms vides."""
        if not isinstance(name, str) or not name.strip():
            raise EmptyNameError("Le nom d'une entrée ne peut pas être vide.")
        return name.strip()

    # --- Lecture seule : identifiant et dates de création ---------------
    @property
    def id(self) -> str:
        """Identifiant unique (jamais modifiable)."""
        return self._id

    @property
    def created_at(self) -> datetime:
        """Date et heure de création de l'entrée."""
        return self._created_at

    @property
    def log_date(self) -> date:
        """Date du log auquel l'entrée appartient."""
        return self._log_date

    # --- Signifiants : modifiables mais toujours validés ------------------
    @property
    def signifiers(self) -> set[Signifier]:
        """Signifiants de l'entrée."""
        return self._signifiers

    # --- Signifiants (priorité, idée) -------------------------------------
    @property
    def signifiers(self) -> frozenset[Signifier]:
        """Signifiants actuels de l'entrée (copie en lecture seule)."""
        return frozenset(self._signifiers)

    def add_signifier(self, signifier: Signifier) -> None:
        """Ajoute un signifiant (sans effet s'il est déjà présent).

        :raises TypeError: si ``signifier`` n'est pas un :class:`Signifier`.
        """
        if not isinstance(signifier, Signifier):
            raise TypeError("Un signifiant doit être un objet Signifier.")
        self._signifiers.add(signifier)

    def remove_signifier(self, signifier: Signifier) -> None:
        """Retire un signifiant (sans effet s'il est absent)."""
        self._signifiers.discard(signifier)

    # --- Nom : modifiable mais toujours validé ---------------------------
    @property
    def name(self) -> str:
        """Nom de l'entrée."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Renomme l'entrée.

        :raises EmptyNameError: si le nouveau nom est vide.
        """
        self._name = self._validate_name(value)

    @property
    @abstractmethod
    def symbol(self) -> str:
        """Symbole du rapid logging propre à chaque type d'entrée."""

    def __repr__(self) -> str:
        """Représentation lisible pour le débogage."""
        return f"{type(self).__name__}(name={self._name!r}, id={self._id[:8]})"


class Task(Entry):
    """Une tâche, avec son cycle de vie (à faire, terminée, migrée...)."""

    def __init__(
        self,
        name: str,
        description: str = "",
        log_date: date | None = None,
    ) -> None:
        """Crée une tâche, toujours à l'état « à faire »."""
        super().__init__(name, description, log_date)
        self._state: TaskState = TaskState.TODO
        # Id de la tâche d'origine si celle-ci résulte d'une migration.
        self._origin_id: str | None = None
        # Date prévue si la tâche a été planifiée dans le Future Log.
        self._scheduled_for: date | None = None

    @property
    def state(self) -> TaskState:
        """État actuel (lecture seule : on passe par les méthodes)."""
        return self._state

    @property
    def symbol(self) -> str:
        """Le symbole dépend de l'état de la tâche."""
        return self._state.value

    @property
    def origin_id(self) -> str | None:
        """Identifiant de la tâche migrée dont celle-ci est la suite."""
        return self._origin_id

    @property
    def scheduled_for(self) -> date | None:
        """Date visée si la tâche est planifiée, sinon ``None``."""
        return self._scheduled_for

    def _transition(self, new_state: TaskState) -> None:
        """Change d'état si autorisé, sinon lève une erreur."""
        if new_state not in ALLOWED_TRANSITIONS[self._state]:
            raise InvalidStateTransitionError(
                f"Transition interdite : {self._state.name} "
                f"-> {new_state.name}"
            )
        logger.info(
            "Tâche %s : %s -> %s",
            self._id[:8],
            self._state.name,
            new_state.name,
        )
        self._state = new_state

    def _check_later_date(self, other: date) -> None:
        """Vérifie que ``other`` est une date postérieure au log de la tâche.

        :raises InvalidDateError: si ce n'est pas une date, ou si elle
            n'est pas strictement postérieure.
        """
        if not isinstance(other, date):
            raise InvalidDateError("La date fournie n'est pas valide.")
        if other <= self._log_date:
            raise InvalidDateError(
                f"La date {other} doit être postérieure au {self._log_date}."
            )

    def complete(self) -> None:
        """Marque la tâche comme terminée."""
        self._transition(TaskState.DONE)

    def abandon(self) -> None:
        """Marque la tâche comme abandonnée (devenue sans objet)."""
        self._transition(TaskState.ABANDONED)

    def migrate(self, new_log_date: date) -> Task:
        """Migre la tâche vers un autre jour ou mois.

        La tâche actuelle passe à l'état « migrée » et une **nouvelle**
        tâche (nouvel identifiant) est créée à la nouvelle date. Elle
        garde la trace de son origine dans :attr:`origin_id`.

        :param new_log_date: nouvelle date du log (postérieure à l'actuelle).
        :returns: la nouvelle tâche, à l'état « à faire ».
        :raises InvalidDateError: si la date n'est pas valide.
        :raises InvalidStateTransitionError: si la tâche n'est pas à faire.
        """
        self._check_later_date(new_log_date)
        self._transition(TaskState.MIGRATED)
        new_task = Task(self._name, self.description, new_log_date)
        new_task._origin_id = self._id
        new_task._signifiers = set(self._signifiers)
        return new_task

    def schedule(self, target_date: date) -> None:
        """Planifie la tâche dans le Future Log à une date ultérieure.

        :raises InvalidDateError: si la date n'est pas valide.
        :raises InvalidStateTransitionError: si la tâche n'est pas à faire.
        """
        self._check_later_date(target_date)
        self._transition(TaskState.SCHEDULED)
        self._scheduled_for = target_date


class Event(Entry):
    """Un événement, qui a une date et éventuellement une heure."""

    symbol = "○"  # type: ignore[assignment]

    def __init__(
        self,
        name: str,
        event_date: date,
        event_time: time | None = None,
        description: str = "",
        log_date: date | None = None,
    ) -> None:
        """Crée un événement.

        :raises InvalidDateError: si ``event_date`` n'est pas une vraie date.
        """
        super().__init__(name, description, log_date)
        if not isinstance(event_date, date):
            raise InvalidDateError("La date d'un événement doit être un objet date.")
        self.event_date: date = event_date
        self.event_time: time | None = event_time


class Note(Entry):
    """Une note : une information à retenir, sans notion d'état."""

    symbol = "–"  # type: ignore[assignment]
