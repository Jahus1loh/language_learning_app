SELECT lesson_id, best_score, total, completed_at
FROM lesson_progress
WHERE account_id = %s
