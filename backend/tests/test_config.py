import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from app.config import settings


def test_settings_load_defaults():
    """Verify application configuration loads default settings correctly."""
    assert settings.PROJECT_NAME == "ExamRAG"
    assert settings.API_V1_STR == "/api"
    assert settings.CHUNK_SIZE > 0
    assert settings.CHUNK_OVERLAP < settings.CHUNK_SIZE
    assert isinstance(settings.CORS_ORIGINS, list)
    assert settings.EMBEDDING_DIMENSION == 384
