INSERT INTO lesson_progress (account_id, lesson_id, best_score, total)
    VALUES (%s, %s, %s, %s) AS new
ON DUPLICATE KEY UPDATE
    best_score = GREATEST(lesson_progress.best_score, new.best_score),
    total = new.total
