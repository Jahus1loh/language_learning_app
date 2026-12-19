SELECT s.account_id, m.session_id AS camera_session_id,
       UNIX_TIMESTAMP(m.window_end) AS t,
       m.window_seconds, m.frames, m.face_coverage,
       m.ear, m.mar, m.blinks_per_minute, m.perclos, m.yawns_per_minute, m.yawns
FROM vision_metrics AS m
JOIN vision_sessions AS s ON s.id = m.session_id
ORDER BY m.window_end, m.id
