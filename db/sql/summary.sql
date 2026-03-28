-- Сводка 
-- Визуализация: Таблица

WITH player_matches AS (
    SELECT
        id AS match_id,
        tournament_date,
        tournament_name,
        CASE WHEN player1_id = {{ player_id }} THEN player1_id ELSE player2_id END AS player_id,
        CASE WHEN player1_id = {{ player_id }} THEN player1_name ELSE player2_name END AS player_name,
        CASE
            WHEN player1_id = {{ player_id }} THEN CAST(player1_rating AS VARCHAR)
            ELSE CAST(player2_rating AS VARCHAR)
        END AS rating,
        CASE WHEN {{ player_id }} = player1_id THEN player1_delta ELSE player2_delta END AS delta
    FROM matches
    WHERE
        {{ player_id }} in (player1_id, player2_id)
        AND score1 NOT IN ('W', 'Тех') AND score2 NOT IN ('W', 'Тех') AND NOT (score1 = '0' AND score2 = '0')
)
(
    SELECT 'id' AS name, player_id as value FROM player_matches LIMIT 1
)
UNION ALL
(
    SELECT 'ФИО' AS name, player_name as value FROM player_matches LIMIT 1
)
UNION ALL (
    SELECT
        'Рейтинг' AS name,
        rating
    FROM player_matches
    ORDER BY tournament_date DESC, match_id
    LIMIT 1
)
UNION ALL (
    SELECT
        'Последний турнир: дата' AS name,
        CAST(MAX(tournament_date) AS VARCHAR) AS value
    FROM player_matches
)
UNION ALL
SELECT
    'Последний турнир: дельта' AS name,
    CAST(SUM(delta) AS VARCHAR) AS value
FROM player_matches
WHERE
    tournament_date = (SELECT MAX(tournament_date) from player_matches)
UNION ALL (
    SELECT
        'Последний турнир: название' AS name,
        tournament_name AS value
    FROM player_matches
    WHERE
        tournament_date = (
            SELECT MAX(tournament_date) from matches WHERE {{ player_id }} IN (player1_id, player2_id)
        )
    LIMIT 1
)
