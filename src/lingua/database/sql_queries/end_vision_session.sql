UPDATE vision_sessions
SET ended_at = CURRENT_TIMESTAMP
WHERE id = %s
