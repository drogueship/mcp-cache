-- MySQL / MariaDB Schema for Hinged Firewall & Security Audit Trail
-- Run: mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS hinged_firewall;
USE hinged_firewall;

-- 1. Hinged Allow and Deny List (Multifunction Jail outside fail2ban)
CREATE TABLE IF NOT EXISTS hinged_list (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ip_or_host VARCHAR(255) NOT NULL,
    list_type ENUM('deny', 'allow') NOT NULL,
    reason TEXT NOT NULL,
    status ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    approved_at TIMESTAMP NULL,
    approved_by VARCHAR(100) NULL,
    notes TEXT NULL,
    INDEX idx_target (ip_or_host),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Security Audit Trail (Paper trail for log detections and actions)
CREATE TABLE IF NOT EXISTS security_audit_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    ip_or_host VARCHAR(255) NOT NULL,
    reason TEXT NOT NULL,
    details TEXT NULL,
    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ip_host (ip_or_host),
    INDEX idx_event (event_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Simulated nftables Ruleset (Paper trail of generated firewall rules)
CREATE TABLE IF NOT EXISTS nft_ruleset_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    table_name VARCHAR(100) NOT NULL DEFAULT 'hinged_filter',
    chain_name VARCHAR(100) NOT NULL DEFAULT 'hinged_jail',
    rule_syntax TEXT NOT NULL,
    action ENUM('simulate_add', 'simulate_remove', 'applied') DEFAULT 'simulate_add',
    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
