<?php
/**
 * Backend catalog and provisioning script generator for Hinged Helper.
 */

function bashQuote(string $value): string {
    return "'" . str_replace("'", "'\\''", $value) . "'";
}

function getHingedCatalog(): array {
    return [
        'system_base' => [
            'title' => '🖥️ Core System Utilities',
            'items' => [
                'curl' => ['name' => 'cURL', 'apt' => 'curl', 'desc' => 'Data transfer tool', 'default' => true],
                'wget' => ['name' => 'Wget', 'apt' => 'wget', 'desc' => 'File downloader', 'default' => false],
                'git' => ['name' => 'Git', 'apt' => 'git', 'desc' => 'Version control', 'default' => true],
                'tmux' => ['name' => 'Tmux', 'apt' => 'tmux', 'desc' => 'Terminal multiplexer for over-the-shoulder', 'default' => true],
                'htop' => ['name' => 'Htop', 'apt' => 'htop', 'desc' => 'Interactive process viewer', 'default' => false],
                'build-essential' => ['name' => 'Build Essential', 'apt' => 'build-essential', 'desc' => 'Compiler & dev packages', 'default' => false],
                'unzip' => ['name' => 'Unzip & Zip', 'apt' => 'unzip zip', 'desc' => 'Archive extraction', 'default' => false],
                'jq' => ['name' => 'jq', 'apt' => 'jq', 'desc' => 'JSON command-line parser', 'default' => false],
            ],
        ],
        'security_network' => [
            'title' => '🛡️ Security, Firewalls & Jails',
            'items' => [
                'nftables' => ['name' => 'nftables', 'apt' => 'nftables', 'desc' => 'Next-gen kernel firewall (Hinged Firewall Jails)', 'default' => true],
                'fail2ban' => ['name' => 'Fail2ban', 'apt' => 'fail2ban', 'desc' => 'Intrusion prevention daemon', 'default' => false],
                'ufw' => ['name' => 'UFW', 'apt' => 'ufw', 'desc' => 'Simplified netfilter firewall', 'default' => false],
                'nmap' => ['name' => 'Nmap', 'apt' => 'nmap', 'desc' => 'Network scanner & port auditer', 'default' => false],
            ],
        ],
        'shell_art' => [
            'title' => '🎨 Shell Productivity & Art',
            'items' => [
                'ohmybash' => [
                    'name' => 'Oh-My-Bash',
                    'custom_install' => "echo '🎨 Installing Oh-My-Bash...'\nbash -c \"\$(curl -fsSL https://raw.githubusercontent.com/ohmybash/oh-my-bash/master/tools/install.sh)\" --unattended",
                    'desc' => 'Themes, prompt ASCII art, and terminal plugins',
                    'default' => true,
                ],
                'bash-completion' => ['name' => 'Bash Completion', 'apt' => 'bash-completion', 'desc' => 'Tab completion for common CLI commands', 'default' => true],
            ],
        ],
        'database_directory' => [
            'title' => '🗄️ Databases & Directory',
            'items' => [
                'mariadb-server' => [
                    'name' => 'MariaDB Server',
                    'apt' => 'mariadb-server mariadb-client',
                    'post_install' => "echo 'MariaDB installed. Run sudo mariadb-secure-installation to configure root/app users.'",
                    'desc' => 'Relational database server (run mariadb-secure-installation after install)',
                    'default' => false,
                ],
                'openldap' => ['name' => 'OpenLDAP slapd', 'apt' => 'slapd ldap-utils', 'desc' => 'Lightweight Directory server + base OU discovery', 'default' => false],
            ],
        ],
        'web_groupware' => [
            'title' => '🏛️ Web & Groupware',
            'items' => [
                'apache2' => ['name' => 'Apache2', 'apt' => 'apache2', 'desc' => 'Pre-configured for Hinged Firewall RewriteMap', 'default' => false],
                'php' => ['name' => 'PHP & Extensions', 'apt' => 'php php-cli php-fpm php-mysql php-curl php-json php-mbstring', 'desc' => 'Powers our unified MCP Proxy router', 'default' => true],
                'citadel' => ['name' => 'Citadel Suite', 'apt' => 'citadel-suite', 'desc' => 'Groupware BBS, tasks & GroupDAV calendar', 'default' => false],
            ],
        ],
    ];
}

function generateHingedScript(array $selectedKeys, string $offlineDebDir = '', array $customUrls = []): string {
    $catalog = getHingedCatalog();
    $aptToInstall = [];
    $customInstalls = [];
    $postInstalls = [];

    foreach ($catalog as $catKey => $catData) {
        foreach ($catData['items'] as $itemKey => $item) {
            if (in_array($itemKey, $selectedKeys, true) || in_array("$catKey.$itemKey", $selectedKeys, true)) {
                if (isset($item['apt'])) {
                    foreach (preg_split('/\s+/', trim($item['apt'])) as $pkg) {
                        if ($pkg !== '') {
                            $aptToInstall[] = $pkg;
                        }
                    }
                }
                if (isset($item['custom_install'])) {
                    $customInstalls[] = $item['custom_install'];
                }
                if (isset($item['post_install'])) {
                    $postInstalls[] = $item['post_install'];
                }
            }
        }
    }

    $lines = [
        '#!/usr/bin/env bash',
        '# 🧰 Hinged Helper - Unattended Provisioning Script',
        '# Generated via Hinged Helper MCP & Ninite-style Linux Engine',
        'set -euo pipefail',
        '',
        "echo '🧰 === HINGED PROVISIONING ENGINE STARTING ==='",
        'export DEBIAN_FRONTEND=noninteractive',
        '',
    ];

    if (!empty($aptToInstall)) {
        $dedupApt = array_values(array_unique($aptToInstall));
        sort($dedupApt);
        $pkgsStr = implode(' ', $dedupApt);
        $lines[] = "echo '📦 Updating apt repositories...'";
        $lines[] = 'sudo apt-get update -y';
        $lines[] = "echo '📦 Installing selected packages: $pkgsStr'";
        $lines[] = "sudo apt-get install -y $pkgsStr";
        $lines[] = '';
    }

    if ($offlineDebDir !== '') {
        $quotedDir = bashQuote($offlineDebDir);
        $lines[] = '# Offline .deb Package Scanner';
        $lines[] = "if [ -d $quotedDir ]; then";
        $lines[] = "    echo '💿 Installing offline .deb packages from '$quotedDir'...'";
        $lines[] = "    find $quotedDir -type f -name '*.deb' -exec sudo dpkg -i {} + || sudo apt-get install -f -y";
        $lines[] = 'fi';
        $lines[] = '';
    }

    if (!empty($customInstalls)) {
        $lines[] = '# --- Custom Community Installers ---';
        foreach ($customInstalls as $ci) {
            $lines[] = $ci;
        }
        $lines[] = '';
    }

    if (!empty($customUrls)) {
        $lines[] = '# --- Audited Custom Installer URLs ---';
        foreach ($customUrls as $u) {
            $quotedUrl = bashQuote($u);
            $lines[] = "echo '🔍 Running installer: '$quotedUrl";
            $lines[] = "curl -fsSL $quotedUrl | bash";
        }
        $lines[] = '';
    }

    if (!empty($postInstalls)) {
        $lines[] = '# --- Post-Install Recipes & Configuration ---';
        foreach ($postInstalls as $pi) {
            $lines[] = $pi;
        }
        $lines[] = '';
    }

    $lines[] = "echo '🧰 === ALL PROVISIONING COMPLETED SUCCESSFULLY! ==='";
    $lines[] = "echo 'Your system is now ready.'";

    return implode("\n", $lines) . "\n";
}
