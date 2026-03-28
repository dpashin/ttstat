from datetime import date
from unittest.mock import patch

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Base, Match


@pytest.fixture
def db_engine():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture
def db_session(db_engine):
    session_factory = sessionmaker(bind=db_engine)
    session = session_factory()
    yield session
    session.close()


@pytest.fixture
def mock_db():
    with patch("database.db") as mock:
        yield mock


class TestDatabase:
    def test_add_match(self, db_session):
        from database import Database

        class TestDB(Database):
            def __init__(self, session):
                self.engine = None
                self.Session = sessionmaker(bind=session.bind)

            def get_session(self):
                return db_session

        match_data = {
            "tournament_id": "abc123",
            "tournament_date": date(2026, 3, 12),
            "tournament_name": "Test Tournament",
            "score1": "3",
            "score2": "1",
            "player1_delta": 5.5,
            "player2_delta": None,
            "player1_id": "player1",
            "player1_name": "Player One",
            "player1_rating": 1500.0,
            "player2_id": "player2",
            "player2_name": "Player Two",
            "player2_rating": 1400.0,
        }

        db = TestDB(db_session)
        result = db.add_match(match_data)

        assert result is not None
        saved_match = db_session.query(Match).filter(Match.tournament_id == "abc123").first()
        assert saved_match is not None
        assert saved_match.tournament_id == "abc123"
        assert saved_match.score1 == "3"
        assert saved_match.score2 == "1"

    def test_add_match_duplicate_returns_none(self, db_session):
        from database import Database

        class TestDB(Database):
            def __init__(self, session):
                self.engine = None
                self.Session = sessionmaker(bind=session.bind)

            def get_session(self):
                return db_session

        match_data = {
            "tournament_id": "abc123",
            "tournament_date": date(2026, 3, 12),
            "tournament_name": "Test Tournament",
            "score1": "3",
            "score2": "1",
            "player1_delta": 5.5,
            "player2_delta": None,
            "player1_id": "player1",
            "player1_name": "Player One",
            "player1_rating": 1500.0,
            "player2_id": "player2",
            "player2_name": "Player Two",
            "player2_rating": 1400.0,
        }

        db = TestDB(db_session)
        db.add_match(match_data)
        result = db.add_match(match_data)

        assert result is None

    def test_get_matches(self, db_session):
        match = Match(
            tournament_id="test123",
            tournament_date=date(2026, 3, 12),
            tournament_name="Test",
            score1="3",
            score2="0",
            player1_delta=10.0,
            player2_delta=None,
            player1_id="p1",
            player1_name="P1",
            player1_rating=1500.0,
            player2_id="p2",
            player2_name="P2",
            player2_rating=1400.0,
        )
        db_session.add(match)
        db_session.commit()

        from database import Database

        class TestDB(Database):
            def __init__(self, session):
                self.engine = None
                self.Session = sessionmaker(bind=session.bind)

            def get_session(self):
                return db_session

        db = TestDB(db_session)
        matches = db.get_matches()
        assert len(matches) == 1
        assert matches[0].tournament_id == "test123"

    def test_get_matches_filter_by_player(self, db_session):
        match1 = Match(
            tournament_id="t1",
            tournament_date=date(2026, 3, 12),
            tournament_name="Test",
            score1="3",
            score2="0",
            player1_delta=10.0,
            player2_delta=None,
            player1_id="p1",
            player1_name="P1",
            player1_rating=1500.0,
            player2_id="p2",
            player2_name="P2",
            player2_rating=1400.0,
        )
        match2 = Match(
            tournament_id="t2",
            tournament_date=date(2026, 3, 13),
            tournament_name="Test2",
            score1="2",
            score2="3",
            player1_delta=-5.0,
            player2_delta=None,
            player1_id="p2",
            player1_name="P2",
            player1_rating=1400.0,
            player2_id="p3",
            player2_name="P3",
            player2_rating=1300.0,
        )
        db_session.add_all([match1, match2])
        db_session.commit()

        from database import Database

        class TestDB(Database):
            def __init__(self, session):
                self.engine = None
                self.Session = sessionmaker(bind=session.bind)

            def get_session(self):
                return db_session

        db = TestDB(db_session)
        matches = db.get_matches(player_id="p1")
        assert len(matches) == 1

    def test_delete_matches_by_player(self, db_session):
        match1 = Match(
            tournament_id="t1",
            tournament_date=date(2026, 3, 12),
            tournament_name="Test",
            score1="3",
            score2="0",
            player1_delta=10.0,
            player2_delta=None,
            player1_id="p1",
            player1_name="P1",
            player1_rating=1500.0,
            player2_id="p2",
            player2_name="P2",
            player2_rating=1400.0,
        )
        match2 = Match(
            tournament_id="t2",
            tournament_date=date(2026, 3, 13),
            tournament_name="Test2",
            score1="2",
            score2="3",
            player1_delta=-5.0,
            player2_delta=None,
            player1_id="p1",
            player1_name="P1",
            player1_rating=1510.0,
            player2_id="p3",
            player2_name="P3",
            player2_rating=1300.0,
        )
        db_session.add_all([match1, match2])
        db_session.commit()

        from database import Database

        class TestDB(Database):
            def __init__(self, session):
                self.engine = None
                self.Session = sessionmaker(bind=session.bind)

            def get_session(self):
                return db_session

        db = TestDB(db_session)
        deleted = db.delete_matches_by_player("p1")
        assert deleted == 2

        matches = db.get_matches(player_id="p1")
        assert len(matches) == 0

    def test_add_match_normalizes_player_order(self, db_session):
        from database import Database

        class TestDB(Database):
            def __init__(self, session):
                self.engine = None
                self.Session = sessionmaker(bind=session.bind)

            def get_session(self):
                return db_session

        match_data = {
            "tournament_id": "norm123",
            "tournament_date": date(2026, 3, 12),
            "tournament_name": "Test Tournament",
            "score1": "3",
            "score2": "1",
            "player1_delta": 5.5,
            "player2_delta": None,
            "player1_id": "zzz999",
            "player1_name": "Player Z",
            "player1_rating": 1500.0,
            "player2_id": "aaa111",
            "player2_name": "Player A",
            "player2_rating": 1400.0,
        }

        db = TestDB(db_session)
        db.add_match(match_data)

        saved_match = db_session.query(Match).filter(Match.tournament_id == "norm123").first()
        assert saved_match is not None
        assert saved_match.player1_id == "aaa111"
        assert saved_match.player1_name == "Player A"
        assert float(saved_match.player1_rating) == 1400.0
        assert saved_match.player2_id == "zzz999"
        assert saved_match.player2_name == "Player Z"
        assert float(saved_match.player2_rating) == 1500.0
        assert saved_match.player1_delta is None
        assert float(saved_match.player2_delta) == 5.5
        assert saved_match.score1 == "1"
        assert saved_match.score2 == "3"

    def test_add_match_normalizes_score_inversion(self, db_session):
        from database import Database

        class TestDB(Database):
            def __init__(self, session):
                self.engine = None
                self.Session = sessionmaker(bind=session.bind)

            def get_session(self):
                return db_session

        match_data = {
            "tournament_id": "score123",
            "tournament_date": date(2026, 3, 12),
            "tournament_name": "Test Tournament",
            "score1": "3",
            "score2": "2",
            "player1_delta": 5.24,
            "player2_delta": None,
            "player1_id": "zzz999",
            "player1_name": "Player Z",
            "player1_rating": 500.0,
            "player2_id": "aaa111",
            "player2_name": "Player A",
            "player2_rating": 510.0,
        }

        db = TestDB(db_session)
        result = db.add_match(match_data)

        assert result is not None
        saved_match = db_session.query(Match).filter(Match.tournament_id == "score123").first()
        assert saved_match is not None
        assert saved_match.player1_id == "aaa111"
        assert saved_match.player2_id == "zzz999"
        assert saved_match.score1 == "2"
        assert saved_match.score2 == "3"
        assert saved_match.player1_delta is None
        assert float(saved_match.player2_delta) == 5.24

    def test_add_match_normalizes_non_digit_score(self, db_session):
        from database import Database

        class TestDB(Database):
            def __init__(self, session):
                self.engine = None
                self.Session = sessionmaker(bind=session.bind)

            def get_session(self):
                return db_session

        match_data = {
            "tournament_id": "tech123",
            "tournament_date": date(2026, 3, 12),
            "tournament_name": "Test Tournament",
            "score1": "Тех",
            "score2": "W",
            "player1_delta": 0.0,
            "player2_delta": None,
            "player1_id": "zzz999",
            "player1_name": "Player Z",
            "player1_rating": 500.0,
            "player2_id": "aaa111",
            "player2_name": "Player A",
            "player2_rating": 510.0,
        }

        db = TestDB(db_session)
        result = db.add_match(match_data)

        assert result is not None
        saved_match = db_session.query(Match).filter(Match.tournament_id == "tech123").first()
        assert saved_match is not None
        assert saved_match.player1_id == "aaa111"
        assert saved_match.player2_id == "zzz999"
        assert saved_match.score1 == "Тех"
        assert saved_match.score2 == "W"
