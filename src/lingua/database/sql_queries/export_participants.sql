-- Pilot export: no username, email or password, only the pseudonymous account id.
SELECT a.id AS account_id,
       UNIX_TIMESTAMP(a.registered) AS registered_t,
       l.level,
       UNIX_TIMESTAMP(l.chosen_at) AS level_chosen_t
FROM accounts AS a
LEFT JOIN learner_levels AS l ON l.account_id = a.id
ORDER BY a.id
