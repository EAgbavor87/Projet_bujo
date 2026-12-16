"""Exceptions personnalisées de la bibliothèque bujo.

Toutes héritent de :class:`BujoError`, ce qui permet à un utilisateur
de la bibliothèque d'attraper toutes nos erreurs d'un seul ``except``.
"""


class BujoError(Exception):
    """Classe de base de toutes les erreurs de la bibliothèque."""


class EmptyNameError(BujoError):
    """Levée quand on essaie de créer ou renommer une entrée sans nom."""


class InvalidDateError(BujoError):
    """Levée quand une date ou une heure fournie n'est pas valide."""


class EntryNotFoundError(BujoError):
    """Levée quand aucune entrée ne correspond à l'identifiant demandé."""


class InvalidStateTransitionError(BujoError):
    """Levée quand on demande un changement d'état interdit.

    Exemple : terminer une tâche déjà abandonnée.
    """
