from unittest.mock import MagicMock, patch

import pytest

from parser import MatchParser


class TestMatchParser:
    def test_extract_id_with_valid_url(self):
        parser = MatchParser()
        result = parser._extract_id("https://r.ttw.ru/players/?id=6490cf5")
        assert result == "6490cf5"

    def test_extract_id_with_tournament_url(self):
        parser = MatchParser()
        result = parser._extract_id("https://r.ttw.ru/tournaments/?id=34918ba")
        assert result == "34918ba"

    def test_extract_id_with_none(self):
        parser = MatchParser()
        result = parser._extract_id(None)
        assert result is None

    def test_extract_id_with_no_id(self):
        parser = MatchParser()
        result = parser._extract_id("https://r.ttw.ru/players/")
        assert result is None

    def test_parse_html(self, sample_html):
        parser = MatchParser()
        matches = parser.parse_html(sample_html)

        assert len(matches) > 0
        first_match = matches[0]
        assert first_match["player1_id"] == "testid123"
        assert first_match["player1_name"] == "Тестовый Иван Иванович"
        assert "tournament_id" in first_match
        assert "tournament_date" in first_match
        assert "score1" in first_match
        assert "score2" in first_match
        assert "player2_id" in first_match
        assert "player2_name" in first_match

    def test_parse_html_player2_delta_is_none(self, sample_html):
        parser = MatchParser()
        matches = parser.parse_html(sample_html)

        assert len(matches) > 0
        for match in matches:
            assert match["player1_delta"] is not None
            assert match["player2_delta"] is None
        parser = MatchParser()
        matches = parser.parse_html("<html><body></body></html>")
        assert matches == []

    def test_parse_html_no_games_container(self):
        parser = MatchParser()
        html = """
        <html>
            <h1><span>Test Player</span></h1>
            <div id="diagramm" data-player-id="123"></div>
        </html>
        """
        matches = parser.parse_html(html)
        assert matches == []

    def test_fetch_html_from_file(self, tmp_path):
        parser = MatchParser()
        test_file = tmp_path / "test.html"
        test_file.write_text("<html><body>Test Content</body></html>", encoding="utf-8")
        content = parser.fetch_html_from_file(str(test_file))
        assert len(content) > 0
        assert "Test Content" in content

    def test_fetch_html_from_file_not_found(self):
        parser = MatchParser()
        with pytest.raises(Exception) as exc_info:
            parser.fetch_html_from_file("/nonexistent/file.html")
        assert "not found" in str(exc_info.value)

    @patch("parser.requests.Session")
    def test_fetch_html_success(self, mock_session_class):
        mock_response = MagicMock()
        mock_response.text = "<html>test</html>"
        mock_response.status_code = 200
        mock_response.raise_for_status = MagicMock()
        mock_response.request = MagicMock()
        mock_response.request.method = "GET"
        mock_response.request.url = "https://r.ttw.ru/players/?id=123"
        mock_response.request.headers = {}
        mock_response.request.body = None

        mock_session = MagicMock()
        mock_session.get.return_value = mock_response
        mock_session_class.return_value = mock_session

        parser = MatchParser()
        result = parser.fetch_html("https://r.ttw.ru/players/?id=123")
        assert result == "<html>test</html>"

    @patch("parser.requests.Session")
    def test_fetch_html_http_error(self, mock_session_class):
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.text = "Not Found"
        mock_response.raise_for_status.side_effect = Exception("HTTP 404")
        mock_response.request = MagicMock()
        mock_response.request.method = "GET"
        mock_response.request.url = "https://r.ttw.ru/players/?id=123"
        mock_response.request.headers = {}
        mock_response.request.body = None

        mock_session = MagicMock()
        mock_session.get.return_value = mock_response
        mock_session_class.return_value = mock_session

        parser = MatchParser()
        with pytest.raises(Exception) as exc_info:
            parser.fetch_html("https://r.ttw.ru/players/?id=123")
        assert "HTTP 404" in str(exc_info.value)
