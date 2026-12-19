INSERT INTO learner_levels (account_id, level)
    VALUES (%s, %s) AS new
ON DUPLICATE KEY UPDATE
    level = new.level,
    chosen_at = CURRENT_TIMESTAMP
