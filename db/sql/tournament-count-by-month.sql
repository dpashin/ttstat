-- Количество турниров, по месяцам
-- Визуализация: линия.
SELECT
    date_trunc ('month', tournament_date) + interval '1 month' - interval '1 day' AS last_month_day,
    (
				CASE WHEN {{ player_id }} = player1_id
				THEN
					(CASE WHEN SCORE IN ('3:2', '3:1', '3:0', '2:1', '2:0') THEN 1 ELSE 0 END)
				ELSE
					(CASE WHEN SCORE IN ('2:3', '1:3', '0:3', '1:2', '0:2') THEN 1 ELSE 0 END)
				END
			)

    COUNT(DISTINCT tournament_id) AS count
FROM
    matches
WHERE
    {{ player_id }} IN (player1_id, player2_id)
GROUP BY
    1
ORDER BY
    1