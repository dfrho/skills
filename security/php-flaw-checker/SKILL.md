---
name: "php-flaw-checker"
description: "Check whether a website or server is vulnerable to the PHP2Shell flaws (CVE-2026-109618, CVE-2026-109619). Use when someone asks if their PHP, WordPress, cPanel or Plesk site is patched, vulnerable or compromised."
license: MIT
metadata:
  author: dfrho
  version: "1.0"
---

# PHP Flaw Checker (PHP2Shell)

Helps a site owner determine whether their site is exposed to PHP2Shell, two critical unauthenticated remote code execution flaws in the PHP engine itself (CVE-2026-109618 and CVE-2026-109619, both CVSS v4.0 9.2). Because the bugs are in PHP, any PHP application (WordPress, Laravel, Drupal, Magento, custom code) can be exposed even if its own code is secure.

Key dates: patches shipped October 21, 2026. Attacks may date back to October 17, 2026, so a patched site still needs a compromise check.

Before answering, do a quick web search for "PHP2Shell" to confirm the fixed versions below are still current and whether any follow-up advisories have been published. Facts in this skill were accurate as of late November 2026.

## Workflow

Ask the user what kind of site they have (WordPress, a hosting control panel, their own server, or managed hosting) and walk them through only the steps that apply. Keep the language plain; many site owners are not developers.

### 1. Identify the PHP version the website actually runs

- **WordPress:** Tools > Site Health > Info tab > Server section shows the PHP version.
- **cPanel:** "Select PHP Version" or "MultiPHP Manager".
- **Plesk:** the domain's PHP settings page.
- **Server shell:** `php -v` shows the command-line PHP, which can differ from the web runtime (for example PHP-FPM or a per-site version). To see the web runtime, check `php-fpm -v` (or the versioned binary such as `php-fpm8.3 -v`), or temporarily upload a file containing `<?php phpinfo();` and open it in a browser. Delete that file immediately afterward, since it exposes server details.

### 2. Compare against the fixed versions

The site is patched only if running one of these or newer within the same branch:

| Branch | Fixed in |
|---|---|
| 8.5 | 8.5.12 |
| 8.4 | 8.4.27 |
| 8.3 | 8.3.36 |
| 8.2 | 8.2.35 |
| 8.1 and older | No official release. Treat as vulnerable and upgrade to a supported branch. |

Note: PHP published source-only fix branches for 7.4, 8.0 and 8.1 for people building from source or using an LTS vendor. Unless the user can show a vendor build that includes those fixes, treat 8.1 and older as vulnerable.

### 3. Account for distro backports and managed hosting

Linux distributions often backport fixes without changing the upstream version number, so a version that looks old may be patched. Confirm with the package changelog:

- Debian/Ubuntu: `apt changelog php8.x-common | grep -E 'CVE-2026-10961[89]'` (or check the Ubuntu/Debian CVE tracker pages).
- RHEL/AlmaLinux/Rocky: `rpm -q php-common`, then `rpm -q --changelog php-common | grep -E 'CVE-2026-10961[89]'`, and compare with the vendor's patched package list.
- Ubuntu 20.04 and 18.04 receive the fix only through Ubuntu Pro (`sudo pro fix CVE-2026-109618`).

A changelog entry naming CVE-2026-109618 and CVE-2026-109619 is the clearest proof of a fix.

On shared or managed hosting, have the user ask the provider directly whether the PHP2Shell fix is applied, and to name the patched package build or their advisory. Offer to draft that message.

### 4. Make sure the patch is live

After upgrading, every web-serving PHP process must be restarted (PHP-FPM, Apache with mod_php, LiteSpeed, etc.). A patched package on disk does nothing until the running workers reload. Have the user re-check the web runtime version from step 1 afterward.

Temporary configuration mitigations exist in PHP's advisory, but they only reduce exposure. Upgrading and restarting is the only complete fix, so steer the user there.

### 5. Check for compromise

Because exploitation may have started October 17, 2026, review the site for:

- Unfamiliar administrator accounts or newly installed plugins/themes.
- Unexpected `.php` files, especially in upload folders (for WordPress, `wp-content/uploads`). On a server: `find /path/to/site -name '*.php' -newermt 2026-10-17` lists PHP files changed since then.
- Strange scheduled tasks (cron jobs, or WordPress cron entries) and unexpected redirects.
- Web server access logs since October 17 showing unusual large multipart POST requests or requests to unknown `.php` files.

If anything suspicious turns up, advise taking a backup for evidence, then restoring from a known-good backup from before October 17, rotating all passwords and keys (admin users, database, hosting panel, SFTP), and involving the host or a security professional. A compromised server may need to be rebuilt rather than cleaned.

## Output

Give the user a short verdict first: Patched, Vulnerable, or Unknown (need more info), with the specific reason (version found and the fixed version for that branch). Then list the concrete next steps that apply to their setup, followed by the compromise checklist. Do not ask for or accept passwords or hosting credentials; the user runs commands and checks panels themselves.