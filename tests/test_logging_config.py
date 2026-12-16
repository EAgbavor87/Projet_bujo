"""Tests de la configuration des logs."""

import logging

import pytest

from bujo import logging_config
from bujo.logging_config import LOGGER_NAME, setup_logging


@pytest.fixture(autouse=True)
def clean_handlers():
    """Retire les handlers installés après chaque test (libère les fichiers)."""
    yield
    logger = logging.getLogger(LOGGER_NAME)
    for handler in logging_config._installed_handlers:
        logger.removeHandler(handler)
        handler.close()
    logging_config._installed_handlers.clear()


def _flush():
    for handler in logging_config._installed_handlers:
        handler.flush()


def test_creates_both_log_files(tmp_path):
    setup_logging(tmp_path / "logs")
    assert (tmp_path / "logs" / "debug.log").exists()
    assert (tmp_path / "logs" / "error.log").exists()


def test_debug_file_gets_everything_error_file_only_errors(tmp_path):
    setup_logging(tmp_path)
    log = logging.getLogger("bujo.test")
    log.debug("message-debug")
    log.error("message-erreur")
    _flush()
    debug_text = (tmp_path / "debug.log").read_text(encoding="utf-8")
    error_text = (tmp_path / "error.log").read_text(encoding="utf-8")
    assert "message-debug" in debug_text and "message-erreur" in debug_text
    assert "message-erreur" in error_text
    assert "message-debug" not in error_text


def test_calling_twice_does_not_duplicate_lines(tmp_path):
    setup_logging(tmp_path)
    setup_logging(tmp_path)
    logging.getLogger("bujo.test").error("une-seule-fois")
    _flush()
    text = (tmp_path / "error.log").read_text(encoding="utf-8")
    assert text.count("une-seule-fois") == 1
