# bujo

Bibliothèque Python de **Bullet Journal**, inspirée de la méthode de
Ryder Carroll. Elle gère trois types d'entrées (tâches, événements, notes)
identifiées par un identifiant unique, avec un cycle de vie complet pour
les tâches : à faire, terminée, migrée, planifiée, abandonnée.

## Installation

Avec conda (recommandé) :

```bash
conda env create -f environment.yml
conda activate bujo
```

Ou avec pip, dans un environnement virtuel :

```bash
pip install -r requirements.txt
```

## Utilisation

```python
from datetime import date, timedelta

from bujo import Journal, Note, setup_logging
from bujo.display import format_entries, legend

setup_logging("logs")            # écrit logs/debug.log et logs/error.log
journal = Journal()

courses = journal.add_task("Faire les courses", "Pain et lait")
projet = journal.add_task("Rendre le projet")
journal.add(Note("Idée de cadeau"))

journal.complete_task(courses.id)                        # tâche terminée
journal.migrate_task(projet.id, date.today() + timedelta(days=1))

print(legend())
print(format_entries(journal.entries_for_day(date.today())))
```

Un scénario complet est fourni : `python demo.py`.


### Daily Log, Monthly Log et migration

```python
from datetime import time

from bujo import Journal, Signifier
from bujo.daily_log import DailyLog
from bujo.monthly_log import MonthlyLog

journal = Journal()
log = DailyLog(journal)                      # le journal d'aujourd'hui
projet = log.add_task("Rendre le projet")
projet.add_signifier(Signifier.PRIORITY)     # affiché : * • Rendre le projet
log.add_event("Dentiste", time(14, 30))

print(log.render())
log.migrate_pending()                        # tâches non terminées -> demain
print(MonthlyLog(journal, 2026, 12).render()) 
```

## Les symboles du rapid logging

| Symbole | Signification |
| --- | --- |
| • | Tâche à faire |
| × | Tâche terminée |
| > | Tâche migrée |
| < | Tâche planifiée (Future Log) |
| ~ | Tâche abandonnée (texte barré) |
| ○ | Événement |
| – | Note |
| * | Signifiant : priorité (placé devant le symbole) |
| ! | Signifiant : idée (placé devant le symbole) |

## Structure du projet

```
 bujo/                      Le package (code de la bibliothèque)
    __init__.py              Exports publics
    entries.py               Entry (abstraite), Task, Event, Note, TaskState, Signifier
    journal.py               Journal : stockage et actions sur les entrées
    daily_log.py             DailyLog : le journal d'une journée
    monthly_log.py           MonthlyLog : calendrier et tâches d'un mois
    display.py               Affichage avec les symboles du rapid logging
    exceptions.py            Exceptions personnalisées
    logging_config.py        Logs : debug.log et error.log
  tests/                     Tests unitaires pytest
    test_entries.py          Entrées et cycle de vie des tâches
    test_journal.py          Journal
    test_daily_log.py        Daily Log
    test_monthly_log.py      Monthly Log
    test_migration.py        Migration d'un jour ou d'un mois vers le suivant
    test_signifiers.py       Signifiants
    test_display.py          Affichage
    test_logging_config.py   Configuration des logs
  logs/                      Fichiers de logs produits par demo.py
  .github/workflows/ci.yml   Pipeline CI (flake8, interrogate, pytest)
  demo.py                    Scénario de démonstration
  environment.yml            Environnement conda
  requirements.txt           Dépendances
  pytest.ini, .flake8        Configuration de pytest et de flake8
```

Chaque entrée est identifiée par un `id` unique (UUID) : deux tâches peuvent
avoir le même nom, et une tâche migrée garde la trace de son origine
(`origin_id`).

## Qualité du code

```bash
pytest                                          # tests unitaires
pytest --cov=bujo --cov-fail-under=90           # couverture (au moins 90 %)
flake8 .                                        # style PEP 8
interrogate -v --fail-under 100 bujo demo.py    # docstrings partout
```

Ces trois vérifications sont exécutées automatiquement par GitHub Actions
à chaque push (`.github/workflows/ci.yml`).


## API

### Entrées (`bujo.entries`)

| Classe | Rôle | Éléments principaux |
| --- | --- | --- |
| `Entry` | Classe de base abstraite : identifiant unique, nom, description, dates, signifiants | `id`, `name`, `description`, `created_at`, `log_date`, `symbol`, `signifiers`, `add_signifier()`, `remove_signifier()` |
| `Task` | Tâche avec un état (`TaskState`) | `state`, `complete()`, `abandon()`, `migrate(date)`, `schedule(date)`, `origin_id`, `scheduled_for` |
| `Event` | Événement daté, avec une heure facultative | `event_date`, `event_time` |
| `Note` | Information à retenir, sans état | |

### Journal (`bujo.journal.Journal`)

| Méthode | Effet |
| --- | --- |
| `add(entry)` | Ajoute une entrée déjà construite |
| `add_task(name, description, log_date)` | Crée et ajoute une tâche |
| `add_event(name, event_date, event_time, description, log_date)` | Crée et ajoute un événement |
| `add_note(name, description, log_date)` | Crée et ajoute une note |
| `get(entry_id)` | Renvoie une entrée, ou lève `EntryNotFoundError` |
| `remove(entry_id)` | Supprime une entrée |
| `pending_tasks(log_date)` | Liste les tâches à faire (d'un jour si précisé) |
| `entries_for_day(log_date)` | Liste toutes les entrées d'un jour |
| `complete_task(id)` / `abandon_task(id)` | Termine ou abandonne une tâche |
| `migrate_task(id, date)` | Migre une tâche vers une date ultérieure |
| `schedule_task(id, date)` | Planifie une tâche dans le journal du futur (Future Log) |
| `entries` | Copie de toutes les entrées |

### Affichage (`bujo.display`)

| Fonction | Effet |
| --- | --- |
| `legend()` | Renvoie la clé des symboles |
| `format_entry(entry)` | Met en forme une entrée avec son symbole |
| `format_entries(entries)` | Met en forme plusieurs entrées, une par ligne |

### Signifiants (`bujo.entries.Signifier`)

`Signifier.PRIORITY` (`*`) et `Signifier.IDEA` (`!`). Sur toute entrée :
`add_signifier(s)`, `remove_signifier(s)` et la propriété `signifiers` (lecture seule).
Une tâche migrée garde ses signifiants.

### Daily Log (`bujo.daily_log.DailyLog`)

| Méthode | Effet |
| --- | --- |
| `DailyLog(journal, jour)` | Vue du journal sur un jour (aujourd'hui par défaut) |
| `add_task`, `add_note`, `add_event` | Ajoutent une entrée à ce jour |
| `entries`, `pending_tasks()` | Entrées du jour, tâches à faire |
| `migrate_pending(jour)` | Migre les tâches non terminées (le lendemain par défaut) |
| `render()` | Titre daté puis entrées avec leurs symboles |

### Monthly Log (`bujo.monthly_log.MonthlyLog`)

| Méthode | Effet |
| --- | --- |
| `MonthlyLog(journal, année, mois)` | Vue du journal sur un mois |
| `calendar` | Événements du mois triés par date puis par heure |
| `tasks`, `pending_tasks()` | Tâches du mois, tâches à faire |
| `migrate_pending()` | Migre les tâches non terminées vers le 1er du mois suivant |
| `render()` | Calendrier puis tâches du mois |

### Journaux d'exécution et erreurs

`setup_logging(dossier)` crée `debug.log` (tout) et `error.log` (erreurs seulement).
Toutes les exceptions héritent de `BujoError` :

| Exception | Quand |
| --- | --- |
| `EmptyNameError` | Le nom d'une entrée est vide |
| `InvalidDateError` | Une date est invalide ou antérieure à celle attendue |
| `EntryNotFoundError` | Aucune entrée ne porte cet identifiant |
| `InvalidStateTransitionError` | Changement d'état interdit (terminer une tâche abandonnée, migrer une note) |

## Choix de conception

- **Identifiant unique (UUID)** : deux tâches peuvent avoir le même nom, le nom ne peut donc pas servir de clé.
- **Journal = dictionnaire `id -> entrée`** : retrouver une entrée est immédiat.
- **`Entry` est abstraite** : chaque type d'entrée fournit son propre `symbol` (polymorphisme), et on ne peut pas créer une entrée « générique ».
- **Encapsulation** : les attributs sont privés et exposés par des propriétés. L'état d'une tâche ne change que par ses méthodes, qui vérifient la règle.
- **Table de transitions** (`ALLOWED_TRANSITIONS`) : les règles du cycle de vie sont écrites à un seul endroit, lisible d'un coup d'œil, plutôt que dans des `if` dispersés.
- **Migrer crée une nouvelle tâche** : comme dans le vrai Bullet Journal, l'ancienne reste marquée « migrée » et la nouvelle garde sa trace dans `origin_id`.
- **Exceptions dédiées** héritant de `BujoError` : l'utilisateur peut les attraper toutes d'un coup, ou une par une.
- **Journaux d'exécution** : la bibliothèque ne configure jamais les journaux seule (bonne pratique) ; c'est l'application qui appelle `setup_logging`.
- **Qualité** : tests pytest avec une couverture d'au moins 90 %, style PEP 8 avec flake8, docstrings vérifiées par interrogate, le tout contrôlé par la CI.
- **Daily Log et Monthly Log sont des vues** : ils ne stockent rien, ils lisent et écrivent dans un seul `Journal`. Il n'y a donc jamais deux copies d'une même entrée qui se contredisent.

## Conventions de travail

- Messages de commit en français, avec un préfixe : `feat:`, `fix:`, `docs:`, `test:`, `ci:`.
- Une branche par fonctionnalité (`feature/...`, `docs/...`), une Pull Request relue par l'autre, et une CI verte avant de fusionner.

## Équipe
- Noam Edwards
- Emmanuel Agbavor

Projet réalisé en binôme dans le cadre d'un cours de développement Python.