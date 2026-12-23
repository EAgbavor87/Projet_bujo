"""Affichage du journal avec les symboles du rapid logging."""

from __future__ import annotations

from collections.abc import Iterable

from bujo.entries import Entry, Event, Signifier, Task, TaskState

# La « clé » du Bullet Journal : la légende des symboles utilisés.
SYMBOLS_KEY: dict[str, str] = {
    "•": "Tâche à faire",
    "×": "Tâche terminée",
    ">": "Tâche migrée (reportée à un autre jour ou mois)",
    "<": "Tâche planifiée dans le Future Log",
    "~": "Tâche abandonnée (texte barré)",
    "○": "Événement",
    "–": "Note",
    "*": "Signifiant : priorité (placé devant le symbole)",
    "!": "Signifiant : idée (placé devant le symbole)",
}


def legend() -> str:
    """Renvoie la clé des symboles, une ligne par symbole."""
    return "\n".join(f"{sym}  {meaning}" for sym, meaning in SYMBOLS_KEY.items())


def _strike(text: str) -> str:
    """Barre un texte avec le caractère Unicode combinant U+0336."""
    return "".join(char + "\u0336" for char in text)


def format_entry(entry: Entry) -> str:
    """Met en forme une entrée : ``[signifiants] <symbole> <nom>``.

    Les signifiants (``*``, ``!``) précèdent le symbole. Les tâches
    abandonnées sont barrées, et les événements affichent leur date
    (et leur heure si elle existe).
    """
    name = entry.name
    if isinstance(entry, Task) and entry.state is TaskState.ABANDONED:
        name = _strike(name)
    marks = "".join(sig.value for sig in Signifier if sig in entry.signifiers)
    lead = f"{marks} " if marks else ""
    line = f"{lead}{entry.symbol} {name}"
    if isinstance(entry, Event):
        line += f" ({entry.event_date:%d/%m/%Y}"
        if entry.event_time is not None:
            line += f" {entry.event_time:%H:%M}"
        line += ")"
    return line


def format_entries(entries: Iterable[Entry]) -> str:
    """Met en forme plusieurs entrées, une par ligne."""
    lines = [format_entry(entry) for entry in entries]
    return "\n".join(lines) if lines else "(aucune entrée)"
