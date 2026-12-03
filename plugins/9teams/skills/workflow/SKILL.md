---
name: workflow
description: How to work with 9TEAMS (issues, requests, memos, scenarios, tasks, lists, reports) through the 9teams MCP server. Read the playbook first, show every write as a preview and confirm it only after the user approves that exact text, never invent people's names, and send mail only with explicit approval. Use for any request to find, read, summarise, create or update something in 9TEAMS.
---

# Working with 9TEAMS

9TEAMS is a project tool. Its objects are issues (I), requests (R), memos (M) and scenarios (S), each with tasks (T),
plus lists, reports and workspaces. Codes look like `I1234` or `T5678`. Always cite a code together with its title and
its link, so the user can open it.

You reach 9TEAMS through the MCP server `9teams` of this plugin. It acts as the user's own 9TEAMS account, with the
rights of the API key the user entered: you see what the user sees in the app, and what you write appears under the
user's name in the history.

## 1. Read the playbook first

Before anything else in a session, call the server's `playbook` tool for the project you are about to work in. It
returns the general way of working, the rules of the account and the rules of the project, with a version number.
Those rules come before this skill when they say something more specific. Every write preview repeats the rules
that apply to that object.

If you do not know the project yet, call `playbook` without a project: it lists the projects the user can open. Ask
the user which one.

## 2. Find before you create

Search first, with one term per call, in the languages the project uses and with synonyms. Open each hit and read it
in full (fields, topics, tasks and their last comments) before you say whether something already exists. Creating a
duplicate costs the team more than a second search costs you.

## 3. Every write is a preview first

Every write (create, update, comment, attach, add a link) happens in two steps, and the server enforces them:

1. Call the tool with `dry_run=true` (the default). The server returns the exact text that would be written, the rules that apply to that
   object, and a confirmation code.
2. Show the preview to the user, as is. Wait for a clear approval of that exact text. "Looks fine, go" on the preview
   counts; silence, or approval of an earlier draft, does not.
3. Only then call the tool again with the same arguments, `dry_run=false` and `confirm=<the code>`. Without that code
   the server refuses the write. If the user changes anything, make a new preview: a code is valid only for the
   content it was issued for.

Read the object back afterwards and tell the user what was written, with the code and link.

If the server refuses because the key lacks the right (for example a read-only key), do not retry: give the user the
text so they can paste it into 9TEAMS themselves.

## 4. Never invent names

People (owners, assignees, followers, reporters) always come from 9TEAMS itself: take them from the member list the
server returns, or from the object you are reading. If a name is ambiguous or missing, ask the user. Never guess a
person, an e-mail address, a date or a code.

## 5. Mail only with explicit approval

Some writes make 9TEAMS send e-mail to other people in the user's name (the server says so in the preview, for
example for a comment on a task). Ask for a separate, explicit approval for each of those, naming who will receive
it. A general "go ahead" for a batch of changes is not approval to send mail.

## 6. Keep the key out of sight

The API key lives in the operating system's secure storage and travels in the connection header. Never ask the user
to paste it in the chat, never print it, never write it to a file. If the server answers that the key is invalid or
expired, tell the user to make a new one in 9TEAMS (profile, API keys) and to reconfigure the plugin.

## 7. Links, not copies, and no browser

Do not switch to a browser for links or attachments; the server can do it:

- A clickable link in a topic text, a task description or a comment: write `[text](https://...)`. A bare https
  address also becomes a link.
- A file that lives on SharePoint (or another document store) goes next to the files of a task or topic with `add_link` (the app's
  "Add link"), not as a copy with `attach_file`. On SharePoint, prefer the link by document id
  (`.../_layouts/15/Doc.aspx?sourcedoc={GUID}`): it survives a move or rename. `attach_file` sends the file itself in
  the call (base64), so keep it for small files that are not on SharePoint.
- A template adds all its topics, also the ones you leave empty. For a document with only your own topics, call
  `create_document` with `template="none"`; the preview lists the template topics that would stay empty.

## Answering

Be short. Cite codes with title and link. Say where each statement comes from (which object, which field). Separate
what you read in 9TEAMS from what you assume.
