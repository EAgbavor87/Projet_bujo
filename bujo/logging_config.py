"""Configuration des logs : un fichier de debug et un fichier d'erreurs.

La bibliothèque ne configure jamais les logs toute seule : c'est à
l'application qui l'utilise d'appeler :func:`setup_logging`.
"""

from __future__ import annotations

import logging
from pathlib import Path

LOGGER_NAME = "bujo"
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

# Handlers installés par setup_logging, pour éviter les doublons
# si la fonction est appelée plusieurs fois.
_installed_handlers: list[logging.Handler] = []


def setup_logging(log_dir: str | Path = "logs") -> Path:
    """Active les logs de la bibliothèque dans deux fichiers.

    - ``debug.log`` : tous les messages (DEBUG et plus) ;
    - ``error.log`` : uniquement ERROR et CRITICAL.

    :param log_dir: dossier des fichiers de log (créé s'il n'existe pas).
    :returns: le chemin du dossier de logs.
    """
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.DEBUG)

    for handler in _installed_handlers:
        logger.removeHandler(handler)
        handler.close()
    _installed_handlers.clear()

    formatter = logging.Formatter(LOG_FORMAT)
    for filename, level in (
        ("debug.log", logging.DEBUG),
        ("error.log", logging.ERROR),
    ):
        handler = logging.FileHandler(log_path / filename, encoding="utf-8")
        handler.setLevel(level)
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        _installed_handlers.append(handler)
    return log_path
