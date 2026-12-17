<?php
/**
 * 🎅 Santa's Little Helper - Ninite for Linux & Elves Web Interface
 * Single-page multi-app installer and provisioning dashboard.
 *
 * Run with:
 *   php -S 127.0.0.1:8080 santas_helper/santas_helper.php
 */

require_once __DIR__ . '/santas_helper_backend.php';

$catalog = getSantaCatalog();
$isPost = ($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST';

$selected = [];
if ($isPost) {
    $rawPackages = $_POST['packages'] ?? [];
    $selected = is_array($rawPackages) ? array_map('strval', $rawPackages) : [];
} else {
    foreach ($catalog as $catData) {
        foreach ($catData['items'] as $itemKey => $item) {
            if (!empty($item['default'])) {
                $selected[] = $itemKey;
            }
        }
    }
}

$offlineDebDir = trim((string)($_POST['deb_dir'] ?? ''));
$customUrlsRaw = trim((string)($_POST['custom_urls'] ?? ''));
$targetPane = trim((string)($_POST['tmux_target'] ?? 'santa_workshop:0.0'));
if ($targetPane === '') {
    $targetPane = 'santa_workshop:0.0';
}

$message = '';
$isError = false;
$generatedScript = '';

// Handle Form Submission
if ($isPost) {
    $customUrls = array_values(array_filter(array_map('trim', explode("\n", $customUrlsRaw))));
    $generatedScript = generateSantaScript($selected, $offlineDebDir, $customUrls);

    if (isset($_POST['action_stage_tmux'])) {
        $scriptPath = __DIR__ . '/santas_little_helper.sh';
        file_put_contents($scriptPath, $generatedScript);

        $pythonBin = PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3';
        $payloadB64 = base64_encode(json_encode([
            'root' => dirname(__DIR__),
            'pane' => $targetPane,
            'script' => $scriptPath,
        ], JSON_UNESCAPED_SLASHES));

        $pyCode = 'import base64,json,sys; d=json.loads(base64.b64decode(sys.argv[1])); sys.path.insert(0, d["root"]); from tmux_mcp import TmuxManager; print(json.dumps(TmuxManager().send_keys(d["pane"], f"bash {d[\'script\']}", press_enter=False)))';
        $cmd = sprintf('%s -c %s %s 2>&1', $pythonBin, escapeshellarg($pyCode), escapeshellarg($payloadB64));
        $output = [];
        $exitCode = 0;
        exec($cmd, $output, $exitCode);
        $rawOut = trim(implode("\n", $output));
        $decoded = json_decode($rawOut, true);

        if ($exitCode === 0 && is_array($decoded) && !empty($decoded['success'])) {
            $safePane = htmlspecialchars($targetPane, ENT_QUOTES, 'UTF-8');
            $message = "🎅 Staged script into Tmux pane <code>$safePane</code>! Switch to your tmux window to review and say 'do it!'";
        } else {
            $isError = true;
            $errDetail = htmlspecialchars($rawOut !== '' ? $rawOut : "exit code $exitCode", ENT_QUOTES, 'UTF-8');
            $message = "⚠️ Failed to stage script to Tmux: <code>$errDetail</code>";
        }
    } elseif (isset($_POST['action_download'])) {
        header('Content-Type: application/x-sh');
        header('Content-Disposition: attachment; filename="santas_little_helper.sh"');
        echo $generatedScript;
        exit;
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>🎅 Santa's Little Helper - Ninite for Linux &amp; Elves</title>
    <style>
        :root {
            --bg: #0d1117;
            --card-bg: #161b22;
            --border: #30363d;
            --accent: #2ea043;
            --accent-hover: #3fb950;
            --santa-red: #da3633;
            --text: #c9d1d9;
            --text-heading: #f0f6fc;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            padding: 24px;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--bg);
            color: var(--text);
        }
        .header {
            text-align: center;
            margin-bottom: 24px;
        }
        .header h1 {
            color: var(--text-heading);
            margin: 0 0 8px 0;
            font-size: 2.2rem;
        }
        .header p {
            color: #8b949e;
            margin: 0;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        .card {
            background-color: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 16px;
        }
        .card h3 {
            margin: 0 0 12px 0;
            padding-bottom: 8px;
            border-bottom: 1px solid var(--border);
            color: var(--text-heading);
            font-size: 1.1rem;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .item {
            margin-bottom: 10px;
            display: flex;
            align-items: flex-start;
            gap: 10px;
        }
        .item input[type="checkbox"] {
            margin-top: 3px;
            cursor: pointer;
            accent-color: var(--accent);
            width: 16px;
            height: 16px;
        }
        .item label {
            cursor: pointer;
            font-weight: 500;
            color: var(--text-heading);
        }
        .item .desc {
            font-size: 0.8rem;
            color: #8b949e;
            margin-top: 2px;
        }
        .extra-box {
            background-color: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 24px;
        }
        .extra-box label {
            display: block;
            font-weight: 600;
            margin-bottom: 6px;
            color: var(--text-heading);
        }
        .extra-box input[type="text"], .extra-box textarea {
            width: 100%;
            background: #0d1117;
            border: 1px solid var(--border);
            border-radius: 6px;
            padding: 10px;
            color: #c9d1d9;
            font-family: monospace;
            font-size: 0.9rem;
            margin-bottom: 14px;
        }
        .actions-bar {
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
            margin-bottom: 24px;
            align-items: center;
        }
        .btn {
            background-color: var(--accent);
            color: #ffffff;
            border: none;
            padding: 12px 20px;
            border-radius: 6px;
            font-size: 0.95rem;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.15s ease;
        }
        .btn:hover { background-color: var(--accent-hover); }
        .btn-tmux { background-color: #1f6feb; }
        .btn-tmux:hover { background-color: #388bfd; }
        .btn-download { background-color: #21262d; border: 1px solid var(--border); }
        .btn-download:hover { background-color: #30363d; }
        .alert {
            background-color: rgba(46, 160, 67, 0.15);
            border: 1px solid var(--accent);
            color: #3fb950;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 20px;
        }
        .alert-error {
            background-color: rgba(218, 54, 51, 0.15);
            border-color: var(--santa-red);
            color: #ff7b72;
        }
        .code-preview {
            background-color: #0d1117;
            border: 1px solid var(--border);
            border-radius: 6px;
            padding: 16px;
            font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
            font-size: 0.85rem;
            white-space: pre-wrap;
            overflow-x: auto;
            max-height: 400px;
        }
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <h1>🎅 Santa's Little Helper</h1>
        <p>The Ninite for Linux &amp; Elves — Pick your packages, offline DEBs &amp; Oh-My-Bash, then stage to Tmux or download!</p>
    </div>

    <?php if ($message !== ''): ?>
        <div class="alert<?= $isError ? ' alert-error' : '' ?>"><?= $message ?></div>
    <?php endif; ?>

    <form method="POST">
        <div class="grid">
            <?php foreach ($catalog as $catData): ?>
                <div class="card">
                    <h3><?= htmlspecialchars($catData['title'], ENT_QUOTES, 'UTF-8') ?></h3>
                    <?php foreach ($catData['items'] as $k => $item):
                        $checked = in_array($k, $selected, true) ? 'checked' : '';
                        $safeKey = htmlspecialchars($k, ENT_QUOTES, 'UTF-8');
                    ?>
                        <div class="item">
                            <input type="checkbox" name="packages[]" value="<?= $safeKey ?>" id="pkg_<?= $safeKey ?>" <?= $checked ?>>
                            <div>
                                <label for="pkg_<?= $safeKey ?>"><?= htmlspecialchars($item['name'], ENT_QUOTES, 'UTF-8') ?></label>
                                <div class="desc"><?= htmlspecialchars($item['desc'], ENT_QUOTES, 'UTF-8') ?></div>
                            </div>
                        </div>
                    <?php endforeach; ?>
                </div>
            <?php endforeach; ?>
        </div>

        <!-- Extra Inputs: Offline DEBs & Custom URLs -->
        <div class="extra-box">
            <label for="deb_dir">💿 Offline .deb Packages Directory (dpkg -i batch scanner):</label>
            <input type="text" name="deb_dir" id="deb_dir" placeholder="./debs" value="<?= htmlspecialchars($offlineDebDir, ENT_QUOTES, 'UTF-8') ?>">

            <label for="custom_urls">🔗 Audited Custom Installer URLs (One per line, e.g. curl ... | sh):</label>
            <textarea name="custom_urls" id="custom_urls" rows="2" placeholder="https://raw.githubusercontent.com/.../install.sh"><?= htmlspecialchars($customUrlsRaw, ENT_QUOTES, 'UTF-8') ?></textarea>
        </div>

        <!-- Actions -->
        <div class="actions-bar">
            <button type="submit" name="action_preview" class="btn">🔍 Preview Santa's Script</button>
            <button type="submit" name="action_stage_tmux" class="btn btn-tmux">🚀 Stage to Tmux Tab</button>
            <input type="text" name="tmux_target" value="<?= htmlspecialchars($targetPane, ENT_QUOTES, 'UTF-8') ?>" style="padding: 10px; border-radius: 6px; background:#161b22; border:1px solid #30363d; color:#c9d1d9; width: 180px;" title="Tmux Target Pane">
            <button type="submit" name="action_download" class="btn btn-download">💾 Download setup.sh</button>
        </div>
    </form>

    <?php if ($generatedScript !== ''): ?>
        <h3>📜 Generated Provisioning Script Preview:</h3>
        <div class="code-preview"><?= htmlspecialchars($generatedScript, ENT_QUOTES, 'UTF-8') ?></div>
    <?php endif; ?>
</div>
</body>
</html>
