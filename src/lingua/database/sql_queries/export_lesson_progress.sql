SELECT account_id, lesson_id, best_score, total,
       UNIX_TIMESTAMP(completed_at) AS completed_t
FROM lesson_progress
ORDER BY account_id, completed_at
