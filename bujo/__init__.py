"""bujo : bibliothèque Python de Bullet Journal."""

import logging

from bujo.entries import Entry, Event, Note, Signifier, Task, TaskState
from bujo.exceptions import (
    BujoError,
    EmptyNameError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidStateTransitionError,
)
from bujo.journal import Journal
from bujo.logging_config import setup_logging

# Bonne pratique pour une bibliothèque : pas de message perdu ni d'erreur
# si l'application n'a pas configuré les logs.
logging.getLogger(__name__).addHandler(logging.NullHandler())

__all__ = [
    "Entry",
    "Task",
    "Event",
    "Note",
    "TaskState",
    "Signifier",
    "Journal",
    "setup_logging",
    "BujoError",
    "EmptyNameError",
    "EntryNotFoundError",
    "InvalidDateError",
    "InvalidStateTransitionError",
]
