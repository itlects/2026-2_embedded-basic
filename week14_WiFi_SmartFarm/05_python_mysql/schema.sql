CREATE DATABASE IF NOT EXISTS smartfarm14 CHARACTER SET utf8mb4;
USE smartfarm14;
CREATE TABLE IF NOT EXISTS measurements (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  temperature_c DECIMAL(5,2) NOT NULL,
  humidity_pct DECIMAL(5,2) NOT NULL,
  led_actual BOOLEAN NOT NULL,
  melody_ack BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS control_state (
  id TINYINT PRIMARY KEY,
  led_desired BOOLEAN NOT NULL DEFAULT FALSE,
  melody_seq BIGINT NOT NULL DEFAULT 0
);
INSERT IGNORE INTO control_state (id) VALUES (1);
-- Workbench: create a local account named farm14 using Users and Privileges.
-- Grant SELECT, INSERT, UPDATE only on smartfarm14.*; use a unique password.
