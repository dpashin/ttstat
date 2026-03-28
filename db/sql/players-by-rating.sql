-- Распределение оппонентов по рейтингу, за последний год
-- Визуализация: область

WITH t AS (
    SELECT
        CASE WHEN {{ player_id }} = player1_id THEN player2_id ELSE player1_id END as player_id,
        CASE WHEN {{ player_id }} = player1_id THEN player2_rating ELSE player1_rating END as rating,
        (
            CASE WHEN {{ player_id }} = player1_id
            THEN
                (CASE WHEN score1::int > score2::int AND score1::int >= 2 AND score2::int >= 0 THEN 1 ELSE 0 END)
            ELSE
                (CASE WHEN score2::int > score1::int AND score2::int >= 2 AND score1::int >= 0 THEN 1 ELSE 0 END)
            END
        ) AS win,
        (
            CASE WHEN {{ player_id }} = player1_id
            THEN
                (CASE WHEN score1::int < score2::int AND score1::int >= 0 AND score2::int >= 2 THEN 1 ELSE 0 END)
            ELSE
                (CASE WHEN score2::int < score1::int AND score2::int >= 0 AND score1::int >= 2 THEN 1 ELSE 0 END)
            END
        ) AS loss
    FROM matches
    WHERE
        {{ player_id }} IN (player1_id, player2_id)
        AND tournament_date > CURRENT_DATE - INTERVAL '1 YEAR'
        AND score1 NOT IN ('W', 'Тех') AND score2 NOT IN ('W', 'Тех') AND NOT (score1 = '0' AND score2 = '0')
)
SELECT
	CASE
		WHEN rating < 100 THEN 0
		WHEN rating < 200 THEN 100
		WHEN rating < 300 THEN 200
		WHEN rating < 400 THEN 300
		WHEN rating < 500 THEN 400
		WHEN rating < 600 THEN 500
		WHEN rating < 700 THEN 600
		WHEN rating < 800 THEN 700
	ELSE rating END AS rating,
	SUM(win) as win,
	SUM(loss) as loss
FROM t
GROUP BY 1
ORDER BY 1
