-- Топ-10 соперников, повлиявших на рейтинг за последний месяц
-- Визуализация: таблица
SELECT t.* FROM (
	SELECT
		CASE WHEN {{ player_id }} = player1_id THEN player2_id ELSE player1_id END AS id,
		CASE WHEN {{ player_id }} = player1_id THEN player2_name ELSE player1_name END AS name,
	COUNT(*) as total_matches,
		SUM(
			CASE WHEN {{ player_id }} = player1_id THEN player1_delta ELSE player2_delta END
		) AS delta,
		SUM(
			(
				CASE WHEN {{ player_id }} = player1_id
				THEN
					(CASE WHEN score1::int > score2::int AND score1::int >= 2 AND score2::int >= 0 THEN 1 ELSE 0 END)
				ELSE
					(CASE WHEN score2::int > score1::int AND score2::int >= 2 AND score1::int >= 0 THEN 1 ELSE 0 END)
				END
			)			
		) AS win,

 		SUM(
 			(
 				CASE WHEN {{ player_id }} = player1_id
 				THEN
 					(CASE WHEN score1::int < score2::int AND score1::int >= 0 AND score2::int >= 2 THEN 1 ELSE 0 END)
 				ELSE
 					(CASE WHEN score2::int < score1::int AND score2::int >= 0 AND score1::int >= 2 THEN 1 ELSE 0 END)					
 				END
 			)			
 		) AS loss,
		
		MAX(
			CASE WHEN {{ player_id }} = player1_id THEN player2_rating ELSE player1_rating END
		) as max_rating,
		MAX(tournament_date) AS last_tournment_date
	FROM matches	
	WHERE
		{{ player_id }} IN (player1_id, player2_id)
		AND tournament_date > CURRENT_DATE - INTERVAL '1 MONTH'
		AND score1 NOT IN ('W', 'Тех') AND score2 NOT IN ('W', 'Тех') AND NOT (score1 = '0' AND score2 = '0')
	GROUP BY 1, 2
) t
ORDER BY abs(t.delta) DESC
LIMIT 10