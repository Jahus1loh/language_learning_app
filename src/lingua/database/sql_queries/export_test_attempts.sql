SELECT id AS attempt_id, account_id, unit_id, score, total, passed,
       UNIX_TIMESTAMP(taken_at) AS taken_t
FROM test_attempts
ORDER BY id
