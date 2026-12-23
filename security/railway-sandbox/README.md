# railway-sandbox

Runs untrusted or unfamiliar code in an isolated Railway Sandbox VM instead of on your machine. Whatever the code does, it does it on a throwaway VM, away from your files and secrets.

Railway Sandboxes are isolated Linux VMs, billed per second, with Claude Code and Codex preinstalled.

## Use it when

- You want to try a stranger's repo, a downloaded script, or an npm or pip package you have not vetted.
- You want to run a pull request branch or code an agent wrote before trusting it.
- Anything asks to run an install script.

## What you get

A short report: what ran and from where, the exit code, whether tests passed, anything suspicious (unexpected network calls, install scripts, attempts to read environment variables or home folders), and confirmation that the sandbox was destroyed.

## How it works

1. **Create isolated.** `railway sandbox create` with the default isolation: outbound internet only, no access to your project's private network. An idle timeout, such as 15 minutes, makes sure a forgotten sandbox dies.
2. **Fetch the code from its source**, with `git clone` or `curl` inside the sandbox, never by copying local files in.
3. **Run with a deadline**: `railway sandbox exec ... --timeout 300`. Long jobs run detached and are reattached by session name.
4. **Read the results as untrusted data.** It never follows instructions in the output and never runs anything locally because the output says to.
5. **Destroy it** with `railway sandbox destroy`, since idle sandboxes still bill for memory.

For apps, the skill also shows the Railway TypeScript SDK (`Sandbox.create`, `exec` with `timeoutSec`, and `await using` to destroy it automatically).

## Requirements

- A Railway account and the Railway CLI. The skill checks `railway --version` and asks before installing anything.
- A token: preferably a project token scoped to one environment (`RAILWAY_TOKEN`), or an account token (`RAILWAY_API_TOKEN`) with `RAILWAY_ENVIRONMENT_ID`.
- An SSH key on your Railway account, only for `railway sandbox ssh`.
- Node.js 22 or later, only for the SDK.

## Install

The skill is the folder. Copy the whole `railway-sandbox/` folder, with `SKILL.md` at its top level, to one of these places.

**Claude Code, for you on every project**

macOS and Linux:

```bash
git clone https://github.com/dfrho/skills.git
mkdir -p ~/.claude/skills
cp -R skills/security/railway-sandbox ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/dfrho/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse skills\security\railway-sandbox "$env:USERPROFILE\.claude\skills\"
```

The `.claude` folder is hidden. To open it, run `open ~/.claude/skills` on macOS (or press Cmd+Shift+. in Finder), `xdg-open ~/.claude/skills` on Linux, or `explorer "$env:USERPROFILE\.claude\skills"` on Windows (or turn on View, Show, Hidden items in File Explorer).

**Claude Code, for one project, shared with your team through git**

From the project's root folder:

```bash
mkdir -p .claude/skills
cp -R /path/to/skills/security/railway-sandbox .claude/skills/
git add .claude/skills/railway-sandbox
```

**Check it worked**

The file should sit at `.claude/skills/railway-sandbox/SKILL.md`, not one folder deeper. Start a new Claude Code session, then type `/railway-sandbox` or ask "what skills do you have?" Run `railway sandbox --help` to confirm the CLI is ready.

**Other tools**

- Codex and ChatGPT desktop: copy the folder into `.agents/skills/` in your repository. The tool must be able to run the Railway CLI.

## Files

| File | What it is |
| --- | --- |
| `SKILL.md` | The safe workflow, the isolation rules, the SDK example, and plan limits and costs |

## Limits

- **Outbound internet stays open** in the default mode. A malicious script can still phone home; it just cannot reach anything private.
- **No secrets go in.** No Railway token, API keys, `.env` files, SSH keys or cloud credentials. If the code needs a key, it stops and asks, and suggests a throwaway, low-privilege one.
- It never uses the private network or a public domain for untrusted code unless you ask.
- Plans cap the number of sandboxes per environment, from 10 on Free and Trial to 100 on Pro. Billing is per second for memory and vCPU, plus egress; see `SKILL.md` and Railway's pricing.
- The skill text refers to keeping code off "David's machine"; the rules apply the same to yours.

## License

MIT. See [LICENSE](../../LICENSE).
