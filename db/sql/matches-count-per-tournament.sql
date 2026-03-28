-- Распределение по количеству матчей на турнир
-- Визуализация: Гистограмма. X: Количество матчей; Y - Количество турниров.
SELECT
  matches_count,
  COUNT(*) AS tournament_count
FROM
  (
    SELECT
      tournament_id,
      COUNT(*) AS matches_count
    FROM
      matches
    WHERE
        {{ player_id }} IN (player1_id, player2_id)
        AND score1 NOT IN ('W', 'Тех') AND score2 NOT IN ('W', 'Тех') AND NOT (score1 = '0' AND score2 = '0')
    GROUP BY
      1
  ) t
GROUP BY
  1
ORDER BY
  1