# 9TEAMS plugins for Claude

Nederlandstalige versie: [README_nl.md](README_nl.md)

This repository is a Claude Code plugin marketplace with one plugin, `9teams`. It connects Claude to 9TEAMS so you
can search, read, create and update issues, requests, memos, scenarios, tasks and lists from a conversation, with
your own 9TEAMS account.

| Plugin | What it adds |
|---|---|
| `9teams` | The connection to the hosted 9TEAMS MCP server, signed in with your own API key, the skill `/9teams:workflow` with the way of working and the skill `/9teams:my-work-loop` that follows up your My work |

The plugin holds no scripts and no secrets. All rules are enforced by the 9TEAMS server itself: it serves a playbook
that Claude reads first, and it accepts a write only with the confirmation code of the preview you approved. You see
exactly what will be written before it is written.

The server sits at `https://mcp.9teams.com/mcp` (streamable HTTP). The plugin sends your key in the header
`Authorization: Bearer <your key>` on every call; the server keeps nothing and passes it on to 9TEAMS, so you have
exactly the rights of your key.

## Let your own agent follow up My work (0.3.0)

`/9teams:my-work-loop` runs one round: it reads what waits for you and what changed in your projects, does by itself
only what you allowed in 9TEAMS (nothing by default), proposes or asks the rest, and gives you at most five decisions
to take. It never sends mail, shares, changes access or deletes. Limit it to some projects with
`/9teams:my-work-loop projects=12,15`.

To run it on a schedule (every 2 hours on weekdays from 08:00 to 18:00 is the default):

- Desktop app: create a scheduled task with the instruction `/9teams:my-work-loop` and the custom schedule
  `0 8-18/2 * * 1-5`. It runs while the app is open and the computer is awake.
- Terminal: `/loop 2h /9teams:my-work-loop`, while that session is open.

In 9TEAMS the page **Run with my own agent** (from My work or your user settings) shows the steps and the last
rounds.

## What's new in 0.2.0

Update the plugin (section 3) to get these, all through the same server and your own key:

- **Lists and registers**: read lists, see a row with its comments and proposals, make a new list, and propose a
  change that a person accepts or rejects in the app. Each project can have a decision register.
- **Scenarios and recurring reviews**: update the steps of a scenario (status, outcome, owner, due date) and start
  this month's run of a recurring review from last month's.
- **Project start-up**: read the start-up list of a project, answer its points with sources, and link sources.
- **Handoffs**: say "Do 9TEAMS assignment H-1042" and Claude picks up the assignment made in 9TEAMS, works through
  it and reports back.
- **Meetings**: plan the next meeting, keep attendance, read and update the meeting deck.
- **Presentations**: create, propose changes to, share and publish a presentation.
- **Status reports**: create, read, compare and send status reports.
- **Reports and workspaces**: run reports from the catalog and build a workspace from them.
- **Project playbook and onboarding**: propose changes to a project's playbook, and preview what a new member or
  a departure involves.
- **Files and mail**: list a project's files, search and read mail you have linked to 9TEAMS.
- **Search and comments**: search one project or all of them, add followers, edit your own comments.
- **Better answers**: every 9TEAMS object in an answer is a link, Claude asks before it builds something larger, and a
  Viewer (Meelezer) is never proposed as an owner.

## 1. Create your API key in 9TEAMS

1. Open 9TEAMS in your browser and go to your profile, section **API keys**.
2. Create a key. Give it a name you will recognise (for example the name of your laptop) and only the rights you need. Without **write**, Claude can read
   and comment but every change (fields, new documents, list rows) is refused with a 403.
   Account owners, admins and managers can create keys.
3. Copy the key. 9TEAMS shows it only once. Treat it like a password: do not paste it into a chat, an e-mail or a file.

You can revoke a key there at any time, for example when a laptop is lost.

## 2. Install

### Desktop app (Code tab)

1. In a Code-tab session, click **+** next to the prompt box and choose **Plugins** (or **Add plugins**), then
   **Browse plugins**.
2. If the marketplace `9teams` is not listed, add it once from a terminal (see below) or ask your admin to pre-register
   it (section 4).
3. Pick `9teams`, install it with scope **user**, and paste your API key when the dialog asks for it. Leave the server
   address as it is.
4. Restart the session. Type `/mcp`: the server `plugin:9teams:9teams` should show as connected. Then ask Claude
   "Which 9TEAMS projects can I open?": it reads the playbook and lists them.

### Terminal (Claude Code CLI)

```bash
claude plugin marketplace add 9teams/claude-plugins
```

```bash
claude plugin install 9teams@9teams
```

`claude plugin install` does not ask for the key. Start Claude Code and run:

```text
/plugin configure 9teams@9teams
```

Paste your key there. It goes to your operating system's secure credential store (on macOS the Keychain), never into
a settings file. Restart Claude Code and check with `/mcp` that `plugin:9teams:9teams` is connected.

### Windows

- The desktop app brings its own `claude.exe` and does not put `claude` on your PATH. In PowerShell, call it by its
  full path, under `%LOCALAPPDATA%\Claude-Data\...\claude-code\<version>\claude.exe`.
- If `/plugin configure` is not usable in the desktop app, set the key from PowerShell instead. Paste this one line
  into PowerShell (no `.ps1` file, so the execution policy does not get in the way). It asks for the key without
  showing it and stores it the same way `/plugin configure` does:

```powershell
$k = Read-Host 'API key' -AsSecureString; $exe = (Get-ChildItem "$env:LOCALAPPDATA\Claude-Data" -Recurse -Filter claude.exe -ErrorAction SilentlyContinue | Where-Object FullName -like '*claude-code*' | Sort-Object LastWriteTime | Select-Object -Last 1).FullName; @{ api_key = [System.Net.NetworkCredential]::new('', $k).Password } | ConvertTo-Json -Compress | & $exe plugin configure 9teams@9teams --values-stdin
```

  Then restart the session and check with `/mcp` that `plugin:9teams:9teams` is connected.

## 3. Update

A new version reaches you only after an update:

```bash
claude plugin marketplace update 9teams
```

```bash
claude plugin update 9teams@9teams
```

Then restart Claude Code. In the desktop app you can also update from the plugin panel. Your key and your settings
stay as they are.

## Changing the key or the server address

- New key: `/plugin configure 9teams@9teams` and paste the new key.
- The plugin talks to production by default. To use another 9TEAMS environment, for example staging, set the option
  **9TEAMS MCP server address** in `/plugin configure 9teams@9teams` (or in `/config`) to the address 9TEAMS gives you
  (staging: `https://mcp.betateams.com/mcp`),
  and use a key made in that environment. To go back, enter the production address again: `https://mcp.9teams.com/mcp`.

## 4. For admins: pre-register for a team

Put this in your organisation's managed settings, so every user sees the marketplace and gets the plugin enabled:

```json
{
  "extraKnownMarketplaces": {
    "9teams": {
      "source": { "source": "github", "repo": "9teams/claude-plugins" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "9teams@9teams": true
  }
}
```

Every user still creates and enters their own API key (section 1 and 2): the key decides what they can see and do,
and it is never shared. `autoUpdate` is off by default for third-party marketplaces; turning it on keeps everyone on
the latest version. If your organisation restricts marketplaces with `strictKnownMarketplaces`, add
`{ "source": "github", "repo": "9teams/claude-plugins" }` to that list.

## Tool names

Tools from a plugin get the name `mcp__plugin_9teams_9teams__<tool>`. If you used to register a 9TEAMS MCP server by
hand, its tools were called `mcp__9teams__<tool>`: update permission rules or skills that name them, and remove the
old server once you switched.

## For contributors

- Every change under `plugins/9teams/` needs a higher `version` in both `plugins/9teams/.claude-plugin/plugin.json`
  and `.claude-plugin/marketplace.json`. Without a bump, users keep the old files. CI checks this.
- CI also runs `claude plugin validate` on Linux, macOS and Windows, and checks that nothing private (e-mail
  addresses, local paths, key-like strings, internal hosts) ends up in this public repository.
- Run the checks locally with `python3 tests/check_repo.py`, `python3 tests/check_public.py` and
  `claude plugin validate --strict .`.
