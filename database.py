from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config import config
from models import Match


class Database:
    def __init__(self):
        self.engine = create_engine(config.DATABASE_URL)
        self.Session = sessionmaker(bind=self.engine)

    def get_session(self):
        return self.Session()

    def match_exists(self, match_data) -> bool:
        p1 = match_data["player1_id"]
        p2 = match_data["player2_id"]
        session = self.get_session()
        try:
            return (
                session.query(Match)
                .filter(
                    Match.tournament_id == match_data["tournament_id"],
                    ((Match.player1_id == min(p1, p2)) & (Match.player2_id == max(p1, p2)))
                    | ((Match.player1_id == max(p1, p2)) & (Match.player2_id == min(p1, p2))),
                    Match.score1 == match_data["score1"],
                    Match.score2 == match_data["score2"],
                    Match.player1_delta == match_data["player1_delta"],
                )
                .first()
            ) is not None
        finally:
            session.close()

    def add_match(self, match_data):
        if self.match_exists(match_data):
            return None

        session = self.get_session()
        try:
            p1 = match_data["player1_id"]
            p2 = match_data["player2_id"]
            if p1 <= p2:
                player1_id = p1
                player2_id = p2
                player1_name = match_data["player1_name"]
                player1_rating = match_data["player1_rating"]
                player2_name = match_data["player2_name"]
                player2_rating = match_data["player2_rating"]
                player1_delta = match_data.get("player1_delta")
                player2_delta = match_data.get("player2_delta")
                score1 = match_data["score1"]
                score2 = match_data["score2"]
            else:
                player1_id = p2
                player2_id = p1
                player1_name = match_data["player2_name"]
                player1_rating = match_data["player2_rating"]
                player2_name = match_data["player1_name"]
                player2_rating = match_data["player1_rating"]
                player1_delta = match_data.get("player2_delta")
                player2_delta = match_data.get("player1_delta")
                if match_data["score1"].isdigit() and match_data["score2"].isdigit():
                    score1 = match_data["score2"]
                    score2 = match_data["score1"]
                else:
                    score1 = match_data["score1"]
                    score2 = match_data["score2"]

            match = Match(
                tournament_id=match_data["tournament_id"],
                tournament_date=match_data["tournament_date"],
                tournament_name=match_data["tournament_name"],
                score1=score1,
                score2=score2,
                player1_delta=player1_delta,
                player2_delta=player2_delta,
                player1_id=player1_id,
                player1_name=player1_name,
                player1_rating=player1_rating,
                player2_id=player2_id,
                player2_name=player2_name,
                player2_rating=player2_rating,
            )
            session.add(match)
            session.commit()
            return match
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_matches(self, player_id=None):
        session = self.get_session()
        try:
            query = session.query(Match)
            if player_id:
                query = query.filter(
                    (Match.player1_id == player_id) | (Match.player2_id == player_id)
                )
            return query.all()
        finally:
            session.close()

    def delete_matches_by_player(self, player_id: str) -> int:
        session = self.get_session()
        try:
            deleted = (
                session.query(Match)
                .filter((Match.player1_id == player_id) | (Match.player2_id == player_id))
                .delete()
            )
            session.commit()
            return deleted
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()


# Singleton instance
db = Database()
