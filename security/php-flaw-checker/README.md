# php-flaw-checker

Walks a site owner through checking whether their site or server is exposed to PHP2Shell (CVE-2026-109618 and CVE-2026-109619), two critical remote code execution flaws in the PHP engine itself, and whether it was compromised before it was patched.

Because the bugs are in PHP, any PHP application can be exposed, including WordPress, Laravel, Drupal, Magento and custom code, even if its own code is secure.

## Use it when

- You want to know if your PHP, WordPress, cPanel or Plesk site is patched.
- Your host says it is patched and you want to confirm.
- You think your site may have been compromised.

## What you get

- A verdict first: **Patched**, **Vulnerable** or **Unknown**, with the reason (the PHP version found and the fixed version for that branch).
- The next steps that apply to your setup.
- A compromise checklist.
- On managed hosting, a drafted message asking your provider to confirm the fix.

## How it works

It asks what kind of site you have (WordPress, a hosting control panel, your own server or managed hosting) and walks you through only the steps that apply, in plain language:

1. **Find the PHP version the website actually runs.** Site Health in WordPress, the PHP selector in cPanel or Plesk, or `php-fpm -v` on a server (`php -v` shows the command-line PHP, which can differ).
2. **Compare it with the fixed versions**: 8.5.12, 8.4.27, 8.3.36 or 8.2.35 within the same branch. Treat 8.1 and older as vulnerable unless a vendor build shows the fix.
3. **Allow for distribution backports.** Debian, Ubuntu and RHEL-family packages can carry the fix without a new version number; the package changelog naming both CVEs is the clearest proof.
4. **Make sure the patch is live** by restarting PHP-FPM, Apache or LiteSpeed, then checking the version again.
5. **Check for compromise** since October 17, 2026: unfamiliar admin accounts or plugins, unexpected `.php` files in upload folders, strange scheduled tasks or redirects, unusual requests in the access logs.

Before answering, it searches the web for "PHP2Shell" to confirm the fixed versions are still current and to catch follow-up advisories.

## Requirements

- Web search, to confirm the advisory is still current.
- Access to your site's admin, hosting panel or server shell. You run the commands and check the panels yourself.

## Install

The skill is the folder. Copy the whole `php-flaw-checker/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/security/php-flaw-checker ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\security\php-flaw-checker "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/security/php-flaw-checker .claude/skills/
git add .claude/skills/php-flaw-checker
```

**Check it worked**

The file should sit at `.claude/skills/php-flaw-checker/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/php-flaw-checker` or ask "what skills do you have?"

**Other tools**

- Claude apps: zip the `php-flaw-checker` folder and upload it under Skills in Settings.
- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The version table, the backport and restart checks, and the compromise checklist |

## Limits

- The facts in the skill were accurate as of late November 2026. It checks the web for updates, but confirm against PHP's own advisory.
- Configuration mitigations only reduce exposure. Upgrading PHP and restarting it is the only complete fix.
- It never asks for or accepts passwords or hosting credentials.
- If it finds signs of compromise, it points you to a backup for evidence, a restore from before October 17, password and key rotation, and your host or a security professional. A compromised server may need rebuilding.

## License

MIT. See [LICENSE](../../LICENSE).
