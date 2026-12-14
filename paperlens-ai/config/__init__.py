"""Config package."""

from config.settings import (  # noqa: F401
    CHROMA_DIR,
    DATA_DIR,
    DB_PATH,
    DEFAULT_MODEL,
    DOCS_DIR,
    PROJECT_ROOT,
    PROMPT_DIR,
    RUNTIME_DIR,
    SAMPLE_DIR,
    SETTINGS_FILE,
    SUGGESTED_MODELS,
    SYNTHETIC_DIR,
    UPLOAD_DIR,
    Settings,
    ensure_dirs,
    get_settings,
    reset_settings,
    save_settings,
)
