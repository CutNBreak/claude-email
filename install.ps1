# install.ps1 - skills-only install of claude-email on Windows (no plugin hooks).
#
# The recommended install is the Claude Code plugin, which also wires the hooks:
#   /plugin install email --marketplace CutNBreak/claude-email
#
# This script copies the skills and agents into %USERPROFILE%\.claude instead:
#   irm https://raw.githubusercontent.com/CutNBreak/claude-email/main/install.ps1 | iex
#   .\install.ps1            (from a clone: installs that working tree)

$ErrorActionPreference = "Stop"

$RepoUrl   = "https://github.com/CutNBreak/claude-email"
$SkillsDir = Join-Path $env:USERPROFILE ".claude\skills"
$AgentsDir = Join-Path $env:USERPROFILE ".claude\agents"

function Install-ClaudeEmail {
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "git not found" }

    $temp = $null
    if ((Test-Path ".\.claude-plugin\plugin.json") -and (Test-Path ".\skills\email")) {
        $src = (Get-Location).Path
    } else {
        $temp = Join-Path $env:TEMP "claude-email-$(Get-Random)"
        Write-Host "Cloning $RepoUrl..."
        git clone --depth 1 --quiet $RepoUrl $temp
        $src = $temp
    }

    try {
        New-Item -ItemType Directory -Force -Path $SkillsDir, $AgentsDir | Out-Null

        # skills\<x> installs as email-<x> (email stays email); skills find their shared
        # references and scripts at ..\email\, which this layout keeps.
        Get-ChildItem -Path (Join-Path $src "skills") -Directory | ForEach-Object {
            $target = if ($_.Name -eq "email") { "email" } else { "email-$($_.Name)" }
            $dest = Join-Path $SkillsDir $target
            if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
            Copy-Item -Path $_.FullName -Destination $dest -Recurse
            Write-Host "  skill  $target"
        }

        Get-ChildItem -Path (Join-Path $src "agents") -File -Filter "email-*.md" | ForEach-Object {
            Copy-Item -Path $_.FullName -Destination $AgentsDir -Force
            Write-Host "  agent  $($_.Name)"
        }

        if (Get-Command uv -ErrorAction SilentlyContinue) {
            Write-Host "uv found: scripts install their own dependencies (uv run ...)."
        } elseif (Get-Command py -ErrorAction SilentlyContinue) {
            py -3 -m pip install --user --quiet "dnspython>=2.6"
        } else {
            Write-Host "  note: Python 3.11+ and dnspython are needed for the deliverability audit."
        }
    } finally {
        if ($temp -and (Test-Path $temp)) { Remove-Item -Recurse -Force $temp }
    }

    Write-Host ""
    Write-Host "Installed. In Claude Code run /email (or /email-audit example.com)."
    Write-Host "Hooks are only active with the plugin install: /plugin install email --marketplace CutNBreak/claude-email"
}

Install-ClaudeEmail
