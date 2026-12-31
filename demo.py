"""Petit scénario de démonstration de la bibliothèque bujo."""

from datetime import date, time, timedelta

from bujo import EntryNotFoundError, Journal, Signifier, setup_logging
from bujo.daily_log import DailyLog
from bujo.display import legend
from bujo.monthly_log import MonthlyLog


def main() -> None:
    """Joue un scénario et écrit les fichiers de logs dans ./logs."""
    setup_logging("logs")
    journal = Journal()
    today = date.today()
    tomorrow = today + timedelta(days=1)

    # Le Daily Log du jour : tâches, note, événement et signifiants.
    log = DailyLog(journal, today)
    courses = log.add_task("Faire les courses", "Pain et lait")
    projet = log.add_task("Rendre le projet Python")
    projet.add_signifier(Signifier.PRIORITY)
    log.add_note("Idée : cadeau pour Léa").add_signifier(Signifier.IDEA)
    log.add_event("Rendez-vous dentiste", time(14, 30))
    journal.complete_task(courses.id)

    print(legend())
    print()
    print(log.render())

    # Migration : la tâche non terminée passe au lendemain.
    log.migrate_pending()
    print()
    print(DailyLog(journal, tomorrow).render())

    # Le Monthly Log du mois en cours.
    print()
    print(MonthlyLog(journal, today.year, today.month).render())

    # Cas d'erreur volontaire : il est enregistré dans logs/error.log.
    try:
        journal.get("identifiant-inexistant")
    except EntryNotFoundError as error:
        print(f"\nErreur attendue : {error}")


if __name__ == "__main__":
    main()
