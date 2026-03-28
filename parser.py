import argparse
import logging
import re
import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup

from config import Config
from database import db

logger = logging.getLogger(__name__)


class MatchParser:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": Config.USER_AGENT})  # type: ignore[arg-type]

    def _extract_id(self, href: str | None) -> str | None:
        if not href:
            return None
        match = re.search(r"id=([a-f0-9]+)", href)
        return match.group(1) if match else None

    def fetch_html(self, url: str) -> str:
        response = self.session.get(url, timeout=Config.REQUEST_TIMEOUT)
        try:
            response.raise_for_status()
            return response.text
        except requests.HTTPError:
            request = response.request
            raise Exception(
                f"Error fetching URL {url}: HTTP {response.status_code}\n"
                f"Method: {request.method}\n"
                f"URL: {request.url}\n"
                f"Headers: {dict(request.headers)}\n"
                f"Body: {request.body}\n"
                f"Response body: {response.text[:1000]}"
            )
        except requests.RequestException as e:
            raise Exception(f"Error fetching URL {url}: {e}")

    def parse_html(self, html_content: str) -> list[dict]:
        soup = BeautifulSoup(html_content, "html.parser")
        matches = []

        diagramm = soup.find(id="diagramm")
        player1_id = diagramm.get("data-player-id") if diagramm else None

        h1 = soup.find("h1")
        player1_name = h1.span.text.strip() if h1 and h1.span else None

        games_container = soup.find("div", class_="player-all-games")
        if not games_container:
            return []

        current_tournament = {}
        final_rating = None
        accumulated_delta = 0.0
        for tr in games_container.find_all("tr"):
            rating_cell = tr.find("th", class_="rating-rating-cell")
            if rating_cell:
                final_rating = float(rating_cell.text)
                accumulated_delta = 0.0
                continue

            if final_rating is None:
                continue
            tournament_cell = tr.find("td", class_="game-tournament-name-cell")
            if tournament_cell:
                link = tournament_cell.find("a")
                if link:
                    href = str(link.get("href") or "")
                    tournament_id = self._extract_id(href)
                    tournament_name = link.text.strip()
                    text = tournament_cell.text
                    date_match = re.search(r"(\d{2}\.\d{2}\.\d{4})", text)
                    tournament_date = date_match.group(1) if date_match else None
                    current_tournament = {
                        "id": tournament_id,
                        "name": tournament_name,
                        "date": tournament_date,
                    }
                continue

            score_cell = tr.find("td", class_="game-score-cell")
            name_cell = tr.find("td", class_="game-name-cell")
            delta_cell = tr.find("td", class_="game-delta-cell")

            if score_cell and name_cell and current_tournament:
                score = score_cell.text.strip()
                score_parts = score.split(":")
                score1 = score_parts[0]
                score2 = score_parts[1] if len(score_parts) > 1 else score
                opp_link = name_cell.find("a")

                if opp_link:
                    opp_href = str(opp_link.get("href") or "")
                    player2_id = self._extract_id(opp_href)
                    player2_text = opp_link.text.strip()

                    name_match = re.search(r"^(.+?)\s*\((\d+(?:\.\d+)?)\)", player2_text)
                    if name_match:
                        player2_name = name_match.group(1)
                        player2_rating = float(name_match.group(2))
                    else:
                        player2_name = player2_text
                        player2_rating = 0.0

                    delta_text = delta_cell.text.strip() if delta_cell else "0.00"
                    delta = float(delta_text) if delta_text not in ["0.00", ""] else 0.0

                    player1_rating_after = final_rating - accumulated_delta + delta

                    match_data = {
                        "player1_id": player1_id,
                        "player1_name": player1_name,
                        "player1_rating": player1_rating_after,
                        "tournament_id": current_tournament["id"],
                        "tournament_date": current_tournament["date"],
                        "tournament_name": current_tournament["name"],
                        "score1": score1,
                        "score2": score2,
                        "player2_id": player2_id,
                        "player2_name": player2_name,
                        "player2_rating": player2_rating,
                        "player1_delta": delta,
                        "player2_delta": None,
                    }
                    matches.append(match_data)
                    accumulated_delta += delta

        return matches

    def save_matches_from_url(self, url: str) -> int:
        """Fetch HTML from URL, parse matches, and save to database"""
        try:
            fetch_start = time.perf_counter()
            html_content = self.fetch_html(url)
            fetch_duration = time.perf_counter() - fetch_start
            return self._save_matches(html_content, fetch_duration=fetch_duration)
        except Exception as e:
            logger.error(f"Error processing URL: {e}")
            raise e

    def _save_matches(self, html_content: str, fetch_duration: float | None = None) -> int:
        """Common method to parse HTML and save matches to database"""
        matches = self.parse_html(html_content)

        if not matches:
            logger.error("Ошибка разбора html-страницы")
            return 0

        player1_id = matches[0]["player1_id"]
        deleted = db.delete_matches_by_player(player1_id)
        if deleted > 0:
            logger.info(f"Deleted {deleted} existing matches for player {player1_id}")

        saved_count = 0
        save_start = time.perf_counter()
        for match_data in matches:
            try:
                if isinstance(match_data["tournament_date"], str):
                    match_data["tournament_date"] = datetime.strptime(
                        match_data["tournament_date"], "%d.%m.%Y"
                    ).date()

                result = db.add_match(match_data)
                if result is not None:
                    saved_count += 1
                    logger.info(
                        f"{match_data['tournament_date']} | "
                        f"{match_data['player1_name']} ({match_data['player1_rating']:.2f}) vs "
                        f"{match_data['player2_name']} ({match_data['player2_rating']:.2f}) | "
                        f"{match_data['score1']}:{match_data['score2']}"
                    )

            except Exception as e:
                logger.error(f"Error saving match: {e}")
                continue

        save_duration = time.perf_counter() - save_start
        if fetch_duration is not None:
            logger.info(
                f"Successfully saved {saved_count} matches out of {len(matches)} found "
                f"(fetch: {fetch_duration:.2f}s, save: {save_duration:.2f}s)"
            )
        else:
            logger.info(
                f"Successfully saved {saved_count} matches out of {len(matches)} found "
                f"(save: {save_duration:.2f}s)"
            )

        last_match = matches[0]
        logger.info(
            f"Last tournament: {last_match['tournament_date']} - {last_match['tournament_name']}"
        )

        return saved_count

    ###
    def fetch_html_from_file(self, filepath):
        """Read HTML content from file and return as string"""
        try:
            with open(filepath, encoding="utf-8") as file:
                return file.read()
        except FileNotFoundError:
            raise Exception(f"File {filepath} not found")
        except Exception as e:
            raise Exception(f"Error reading file {filepath}: {e}")

    def save_matches_from_file(self, filepath: str) -> int:
        """Parse matches from file and save to database"""
        try:
            html_content = self.fetch_html_from_file(filepath)
            return self._save_matches(html_content)
        except Exception as e:
            logger.error(f"Error processing file: {e}")
            raise e


###
if __name__ == "__main__":
    Config.validate()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="Парсер статистики матчей")
    parser.add_argument("-p", "--player-id", required=True, help="ID игрока для загрузки")
    parser.add_argument("--cache", help="Использовать файл как кэш вместо загрузки с сайта")

    args = parser.parse_args()

    parser_instance = MatchParser()

    if args.cache:
        parser_instance.save_matches_from_file(args.cache)
    else:
        url = f"https://r.ttw.ru/players/?id={args.player_id}"
        parser_instance.save_matches_from_url(url)
