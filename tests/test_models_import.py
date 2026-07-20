from models.database import Base


def test_database_models_import():
    assert Base is not None
