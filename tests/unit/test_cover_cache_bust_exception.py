# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
import importlib
import sys

import fastapi.templating as ft


def test_cache_bust_except_branch(monkeypatch):
    """Reload `app.main` with a broken `Jinja2Templates` so the `except` path runs."""
    # Backup and replace Jinja2Templates with a fake that raises when assigning globals
    class BadTemplates:
        def __init__(self, *args, **kwargs):
            class Env:
                def __init__(self):
                    # make `globals` behave like a mapping that raises on set
                    self.globals = self

                def __setitem__(self, key, value):
                    raise RuntimeError("force failure during env.globals assignment")

            self.env = Env()

    monkeypatch.setattr(ft, "Jinja2Templates", BadTemplates)

    from importlib.util import spec_from_file_location, module_from_spec
    from pathlib import Path

    p = Path(__file__).resolve()
    main_path = None
    while True:
        candidate = p / "app" / "main.py"
        if candidate.exists():
            main_path = candidate
            break
        if p == p.parent:
            break
        p = p.parent
    assert main_path is not None, "Could not locate app/main.py"
    spec = spec_from_file_location("app._main_reload_test", str(main_path))
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert hasattr(mod, "templates")

    # Cleanup the temporary module
    if "app._main_reload_test" in sys.modules:
        del sys.modules["app._main_reload_test"]
