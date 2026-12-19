"""Petit scénario de démonstration de la bibliothèque bujo."""

from datetime import date, time, timedelta

from bujo import EntryNotFoundError, Journal, setup_logging
from bujo.display import format_entries, legend


def main() -> None:
    """Joue un scénario et écrit les fichiers de logs dans ./logs."""
    setup_logging("logs")
    journal = Journal()
    today = date.today()
    tomorrow = today + timedelta(days=1)

    courses = journal.add_task("Faire les courses", "Pain et lait")
    projet = journal.add_task("Rendre le projet Python")
    journal.add_event("Rendez-vous dentiste", tomorrow, time(14, 30))
    journal.add_note("Idée : cadeau pour Léa")
    journal.complete_task(courses.id)
    journal.migrate_task(projet.id, tomorrow)

    # Cas d'erreur volontaire : il est enregistré dans logs/error.log.
    try:
        journal.get("identifiant-inexistant")
    except EntryNotFoundError as error:
        print(f"Erreur attendue : {error}")

    print(legend())
    print("\nAujourd'hui :")
    print(format_entries(journal.entries_for_day(today)))
    print("\nDemain :")
    print(format_entries(journal.entries_for_day(tomorrow)))


if __name__ == "__main__":
    main()
