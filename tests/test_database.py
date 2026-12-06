from backend.database.models import Base

def test_tables():
    assert len(Base.metadata.tables)==13
