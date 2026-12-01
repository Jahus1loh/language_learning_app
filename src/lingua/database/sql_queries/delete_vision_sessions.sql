-- vision_metrics rows go with their session (ON DELETE CASCADE)
DELETE FROM vision_sessions
WHERE account_id = %s
