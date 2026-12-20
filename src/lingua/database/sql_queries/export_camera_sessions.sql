SELECT id AS camera_session_id, account_id,
       UNIX_TIMESTAMP(started_at) AS started_t,
       UNIX_TIMESTAMP(ended_at) AS ended_t,
       baseline_ear, baseline_mar, baseline_blinks_per_minute,
       baseline_perclos, baseline_yawns_per_minute
FROM vision_sessions
ORDER BY id
