# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
from sqlalchemy import create_engine
from importlib import reload

import app.database_init as db_init
from app.database import get_engine
from app.database import Base


def test_init_and_drop_monkeypatched_engine(tmp_path, monkeypatch):
    path = tmp_path / "tempdb.sqlite"
    engine = get_engine(database_url=f"sqlite:///{path}")
    monkeypatch.setattr(db_init, "engine", engine)
    db_init.init_db()
    Base.metadata.create_all(bind=engine)
    db_init.drop_db()
