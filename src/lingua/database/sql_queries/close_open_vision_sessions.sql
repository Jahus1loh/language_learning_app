-- Sessions cut off by a server restart or crash: end them at their last saved minute
-- (or at their start), so their length is not inflated in the pilot data.
UPDATE vision_sessions AS s
SET s.ended_at = COALESCE(
        (SELECT MAX(m.window_end) FROM vision_metrics AS m WHERE m.session_id = s.id),
        s.started_at)
WHERE s.ended_at IS NULL
