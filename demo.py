"""Petit scénario de démonstration de la bibliothèque bujo."""

from datetime import date, timedelta

from bujo import Journal, Note, setup_logging
from bujo.display import format_entries, legend


def main() -> None:
    """Joue un scénario et écrit les fichiers de logs dans ./logs."""
    setup_logging("logs")
    journal = Journal()
    tomorrow = date.today() + timedelta(days=1)

    courses = journal.add_task("Faire les courses", "Pain et lait")
    projet = journal.add_task("Rendre le projet Python")
    journal.add(Note("Idée : cadeau pour Léa"))
    journal.complete_task(courses.id)
    journal.migrate_task(projet.id, tomorrow)

    print(legend())
    print("\nAujourd'hui :")
    print(format_entries(journal.entries_for_day(date.today())))
    print("\nDemain :")
    print(format_entries(journal.entries_for_day(tomorrow)))


if __name__ == "__main__":
    main()
