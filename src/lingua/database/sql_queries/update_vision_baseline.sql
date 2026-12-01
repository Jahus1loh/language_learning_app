UPDATE vision_sessions
SET baseline_ear = %s,
    baseline_mar = %s,
    baseline_blinks_per_minute = %s,
    baseline_perclos = %s,
    baseline_yawns_per_minute = %s
WHERE id = %s
