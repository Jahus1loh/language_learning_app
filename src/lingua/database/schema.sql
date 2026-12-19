CREATE DATABASE IF NOT EXISTS `pythonlogin`
    DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `pythonlogin`;

CREATE TABLE IF NOT EXISTS `accounts` (
    `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
    `username` varchar(20) NOT NULL,
    `password` varchar(255) NOT NULL,
    `email` varchar(100) NOT NULL,
    `registered` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `username` (`username`),
    UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `lesson_progress` (
    `account_id` int UNSIGNED NOT NULL,
    `lesson_id` varchar(64) NOT NULL,
    `best_score` int UNSIGNED NOT NULL,
    `total` int UNSIGNED NOT NULL,
    `completed_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`account_id`, `lesson_id`),
    CONSTRAINT `fk_lesson_progress_account` FOREIGN KEY (`account_id`)
        REFERENCES `accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `test_attempts` (
    `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
    `account_id` int UNSIGNED NOT NULL,
    `unit_id` varchar(64) NOT NULL,
    `score` int UNSIGNED NOT NULL,
    `total` int UNSIGNED NOT NULL,
    `passed` tinyint(1) NOT NULL,
    `taken_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `account_unit` (`account_id`, `unit_id`),
    CONSTRAINT `fk_test_attempts_account` FOREIGN KEY (`account_id`)
        REFERENCES `accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Stage E2: camera monitoring. Only short-window averages are stored, never video or landmarks.
CREATE TABLE IF NOT EXISTS `vision_consents` (
    `account_id` int UNSIGNED NOT NULL,
    `consented_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`account_id`),
    CONSTRAINT `fk_vision_consents_account` FOREIGN KEY (`account_id`)
        REFERENCES `accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `vision_sessions` (
    `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
    `account_id` int UNSIGNED NOT NULL,
    `started_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `ended_at` datetime NULL,
    `baseline_ear` float NULL,
    `baseline_mar` float NULL,
    `baseline_blinks_per_minute` float NULL,
    `baseline_perclos` float NULL,
    `baseline_yawns_per_minute` float NULL,
    PRIMARY KEY (`id`),
    KEY `account` (`account_id`),
    CONSTRAINT `fk_vision_sessions_account` FOREIGN KEY (`account_id`)
        REFERENCES `accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `vision_metrics` (
    `id` int UNSIGNED NOT NULL AUTO_INCREMENT,
    `session_id` int UNSIGNED NOT NULL,
    `window_end` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `window_seconds` float NOT NULL,
    `frames` int UNSIGNED NOT NULL,
    `face_coverage` float NOT NULL,
    `yawns` int UNSIGNED NOT NULL,
    `ear` float NULL,
    `mar` float NULL,
    `blinks_per_minute` float NULL,
    `perclos` float NULL,
    `yawns_per_minute` float NULL,
    PRIMARY KEY (`id`),
    KEY `session` (`session_id`),
    CONSTRAINT `fk_vision_metrics_session` FOREIGN KEY (`session_id`)
        REFERENCES `vision_sessions` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Pilot study: the English level the learner chose in the first-login survey.
CREATE TABLE IF NOT EXISTS `learner_levels` (
    `account_id` int UNSIGNED NOT NULL,
    `level` varchar(8) NOT NULL,
    `chosen_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`account_id`),
    CONSTRAINT `fk_learner_levels_account` FOREIGN KEY (`account_id`)
        REFERENCES `accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
