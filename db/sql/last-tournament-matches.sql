-- Название: Последний турнир - матчи
-- Визуализация: таблица
SELECT
	CASE WHEN {{ player_id }} = player1_id THEN player2_id ELSE player1_id END as id,
	CASE WHEN {{ player_id }} = player1_id THEN player2_name ELSE player1_name END as name,
	CASE WHEN {{ player_id }} = player1_id THEN score1 || ':' || score2 ELSE score2 || ':' || score1 END as score,
	CASE WHEN {{ player_id }} = player1_id THEN player2_rating ELSE player1_rating END as rating,
	CASE WHEN {{ player_id }} = player1_id THEN player1_delta ELSE player2_delta END as delta
FROM
	matches
WHERE
  	{{ player_id }} IN (player1_id, player2_id)
	AND score1 NOT IN ('W', 'Тех') AND score2 NOT IN ('W', 'Тех') AND NOT (score1 = '0' AND score2 = '0')
	AND tournament_date = (
		SELECT
			MAX(tournament_date)
		from
			matches
		WHERE
		    {{ player_id }} IN (player1_id, player2_id)
			AND score1 NOT IN ('W', 'Тех') AND score2 NOT IN ('W', 'Тех') AND NOT (score1 = '0' AND score2 = '0')
	)
ORDER BY abs(CASE WHEN {{ player_id }} = player1_id THEN player1_delta ELSE player2_delta END) DESC, score1