from sqlalchemy import Column, Date, Integer, Numeric, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Match(Base):
    __tablename__ = "matches"
    id = Column(Integer, primary_key=True)
    tournament_id = Column(String(10), nullable=False)
    tournament_date = Column(Date, nullable=False)
    tournament_name = Column(String(255), nullable=False)
    score1 = Column(String(10), nullable=False)
    score2 = Column(String(10), nullable=False)
    player1_delta = Column(Numeric(10, 2))
    player2_delta = Column(Numeric(10, 2))
    player1_id = Column(String(10), nullable=False)
    player1_name = Column(String(255), nullable=False)
    player1_rating = Column(Numeric(10, 2), nullable=False)
    player2_id = Column(String(10), nullable=False)
    player2_name = Column(String(255), nullable=False)
    player2_rating = Column(Numeric(10, 2), nullable=False)

    def __repr__(self):
        return f"<Match(tournament_id={self.tournament_id}, tournament_date={self.tournament_date}, tournament_name={self.tournament_name}, score1={self.score1}, score2={self.score2}, player1_id={self.player1_id}, player2_id={self.player2_id})>"
