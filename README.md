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

## Structure du projet

```
bujo/
  entries.py         Entry (abstraite), Task, Event, Note, TaskState
  journal.py         Journal : stockage et actions sur les entrées
  display.py         Affichage avec les symboles du rapid logging
  exceptions.py      Exceptions personnalisées
  logging_config.py  Logs : debug.log et error.log
tests/               Tests unitaires pytest
demo.py              Scénario de démonstration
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

## Équipe
- Noam Edwards
- Emmanuel Agbavor

Projet réalisé en binôme dans le cadre d'un cours de développement Python.

## Interface de programmation (API)

### Entrées : `Task`, `Event`, `Note`
- `Entry` : classe abstraite commune, chaque entrée possède un identifiant unique.
- `Task` : une tâche à faire, dont l'état évolue au fil du temps.
  - `complete()` : marque la tâche comme terminée.
  - `abandon()` : marque la tâche comme abandonnée.
  - `migrate()` : reporte la tâche en créant une nouvelle tâche liée à l'ancienne.
  - `schedule()` : planifie la tâche à une date donnée.
- `Event` : un événement rattaché à une date.
- `Note` : une simple note.

### Le journal : `Journal`
- `add_task`, `add_event`, `add_note` : ajoutent une entrée au journal.
- `get` : retrouve une entrée grâce à son identifiant.
- `remove` : supprime une entrée.
- `pending_tasks` : liste les tâches encore à faire.
- `entries_for_day` : liste les entrées d'un jour donné.
- `complete_task`, `abandon_task`, `migrate_task`, `schedule_task` : appliquent à une tâche du journal le changement d'état correspondant.

### Affichage
- `legend` : affiche la légende des symboles.
- `format_entry` : met en forme une entrée.
- `format_entries` : met en forme une liste d'entrées.

### Journaux d'exécution et exceptions
- `setup_logging` : configure les journaux d'exécution (fichiers `logs/debug.log` et `logs/error.log`).
- Exceptions personnalisées : elles héritent toutes de `BujoError`.

## Choix de conception

- **Identifiant unique (UUID)** plutôt que le nom : deux tâches peuvent avoir le même nom.
- **Table de transitions autorisées** plutôt que des `if` éparpillés : les changements de statut permis sont décrits en un seul endroit, plus simple à lire et à tester.
- **Migrer crée une nouvelle tâche** liée par `origin_id`, comme dans le vrai Bullet Journal : on garde la trace de l'ancienne tâche.
- **`Entry` est abstraite** et **les exceptions héritent de `BujoError`** : on peut attraper toutes les erreurs de la bibliothèque d'un coup.
- **La bibliothèque ne configure jamais les logs toute seule** : c'est à l'application qui l'utilise d'appeler `setup_logging`.

## Choix de conception

- **Identifiant unique (UUID)** plutôt que le nom : deux tâches peuvent avoir le même nom.
- **Table de transitions autorisées** plutôt que des `if` éparpillés : les changements de statut permis sont décrits en un seul endroit, plus simple à lire et à tester.
- **Migrer crée une nouvelle tâche** liée par `origin_id`, comme dans le vrai Bullet Journal : on garde la trace de l'ancienne tâche.
- **`Entry` est abstraite** et **les exceptions héritent de `BujoError`** : on peut attraper toutes les erreurs de la bibliothèque d'un coup.
- **La bibliothèque ne configure jamais les logs toute seule** : c'est à l'application qui l'utilise d'appeler `setup_logging`.