SELECT unit_id,
       MAX(passed) AS passed,
       MAX(score) AS best_score,
       MAX(total) AS total,
       COUNT(*) AS attempts
FROM test_attempts
WHERE account_id = %s
GROUP BY unit_id
