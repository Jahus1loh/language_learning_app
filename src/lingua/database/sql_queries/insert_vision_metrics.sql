INSERT INTO vision_metrics (session_id, window_seconds, frames, face_coverage, yawns,
                            ear, mar, blinks_per_minute, perclos, yawns_per_minute)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
