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
