-- График изменения рейтинга
-- Визуализация: линия
SELECT 
    tournament_date,
    MAX(
        CASE WHEN {{ player_id }} = player1_id THEN player1_rating ELSE player2_rating END
    ) as rating
FROM matches
WHERE {{ player_id }} IN (player1_id, player2_id)
GROUP BY 1
ORDER BY 1
