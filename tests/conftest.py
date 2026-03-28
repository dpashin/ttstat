import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Base


@pytest.fixture
def sample_html():
    return """<!DOCTYPE html>
<html lang="ru-RU">
    <head><title>Players</title></head>
    <body>
        <div class="layout-row player-page">
            <div class="layout-container">
                <h1><span>Тестовый Иван Иванович</span></h1>
                <div class="player-header">
                    <div class="player-header-left">
                        <div class="header-rating">500</div>
                    </div>
                    <div class="player-header-right">
                        <div id="diagramm" data-player-id="testid123" data-player-name="Тестовый Иван Иванович"></div>
                    </div>
                </div>
                <div class="player-all-games">
                    <table>
                        <tr>
                            <th colspan="4" class="rating-title-cell">23.03.2026 - 29.03.2026</th>
                            <th class="rating-rating-cell">500.00</th>
                            <th class="rating-delta-cell cell-upped">+5.00</th>
                        </tr>
                        <tr>
                            <td colspan="2" class="game-tournament-name-cell">25.03.2026, <a href="/tournaments/?id=abc123">Test Tournament</a></td>
                            <td class="game-tournament-delta-cell cell-upped">+2.50</td>
                            <td colspan="3"></td>
                        </tr>
                        <tr>
                            <td class="game-score-cell">3:1</td>
                            <td class="game-name-cell"><a href="/players/?id=oponent01">Петров Пётр Петрович (450.00)</a></td>
                            <td colspan="3"></td>
                            <td class="game-delta-cell cell-upped">+2.50</td>
                        </tr>
                        <tr>
                            <td class="game-score-cell">1:3</td>
                            <td class="game-name-cell"><a href="/players/?id=oponent02">Сидоров Сидор Сидорович (480.00)</a></td>
                            <td colspan="3"></td>
                            <td class="game-delta-cell cell-downed">-2.50</td>
                        </tr>
                    </table>
                </div>
            </div>
        </div>
    </body>
</html>"""


@pytest.fixture
def in_memory_db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    session = session_factory()
    yield session
    session.close()
