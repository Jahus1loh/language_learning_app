-- Pilot export: no email or password. The login is read only to keep it as a participant
-- code (e.g. P01A); any other login is dropped in Python (export/mysql_tables.py).
SELECT a.id AS account_id,
       a.username,
       UNIX_TIMESTAMP(a.registered) AS registered_t,
       l.level,
       UNIX_TIMESTAMP(l.chosen_at) AS level_chosen_t
FROM accounts AS a
LEFT JOIN learner_levels AS l ON l.account_id = a.id
ORDER BY a.id
