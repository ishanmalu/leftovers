<img alt="Leftovers. What Claude didn't finish, waiting when you come back. A plugin for Claude Code." src="docs/hero.svg" width="100%">

<p align="center">
  <a href="#install">Install</a> &nbsp;·&nbsp;
  <a href="#commands">Commands</a> &nbsp;·&nbsp;
  <a href="#how-it-works">How it works</a> &nbsp;·&nbsp;
  <a href="#limits">Limits</a> &nbsp;·&nbsp;
  <a href="https://ishanmalu.dev">ishanmalu.dev</a>
</p>

Claude often ends a long task with a "Still to do" list. Close the session, and that list is gone.

**Leftovers keeps it.** Open the project again, tomorrow or in two weeks, and the list is there. Pick an item, and Claude carries on.

<img alt="3 things left from earlier. For Claude: add tests for the login form, and fix the layout on small screens. For you: choose the button colour. Then: /leftovers:show continue 1." src="docs/quests.svg" width="100%">

## Install

You need Claude Code and [Node.js](https://nodejs.org) 18 or later on your `PATH`. In a Claude Code session:

```text
/plugin marketplace add ishanmalu/leftovers
/plugin install leftovers@leftovers
```

Or from a terminal:

```bash
claude plugin marketplace add ishanmalu/leftovers
claude plugin install leftovers@leftovers
```

Then start a new session.

## Try it

1. Work as usual. When Claude ends a reply with a list like this, it is saved:

   ```markdown
   **Still to do:**
   - Add tests for the login form
   - Fix the layout on small screens

   **Left for you:**
   - Choose the button colour
   ```

2. Close the session. The next one opens with those three things.
3. Type `/leftovers:show continue 1`, and Claude picks it up.

## Commands

| Command | What it does |
| --- | --- |
| `/leftovers:show` | Lists what is open in this project |
| `/leftovers:show continue 1` | Claude works on item 1. Without a number: everything under "For Claude" |
| `/leftovers:show done 2` | Closes item 2, because it is finished or you don't want it |
| `/leftovers:show clear` | Closes everything |

You can also ask in your own words, such as "what did we leave unfinished?" or "do the footer one".

## How it works

- **When Claude stops**, a hook reads its last reply. It looks for a heading such as "Still to do", "Not done yet", "What's left" or "Needs you", and saves the list under it.
- **When you start a session**, a second hook shows the open items. If nothing is open, it says nothing.
- **The list follows the work.** A newer list from the same session replaces its older one, so finished items go away. An item that you close stays closed in that session.
- **Claude ticks off its own work.** When it finishes an item, it ends the reply with "Leftover done: …", and the hook closes that item.
- **It knows what to skip:** ticked items, code blocks, and lists of things left alone on purpose.
- **One list per repository.** Subfolders and git worktrees share it.
- **Items go away after 30 days.**

Nothing starts on its own. Claude works on an item only when you ask.

<details>
<summary><b>What it does to your setup</b></summary>

- **Hooks:** two, on `Stop` and `SessionStart`. A hook that fails never stops your work.
- **Files:** it writes only to its own folder in `~/.claude/plugins/data/`. Your repository is not touched. Claude Code deletes the folder when you uninstall the plugin.
- **Privacy:** there is no server, account or telemetry, and the hooks make no network or model calls. The items that you see at the start are also given to Claude as part of your session.
- **Tokens:** about 50 in every session, for the description of the command. A session that starts with open items also gets a short note, with at most 10 items.

</details>

## Limits

- It matches common English headings. A reply that only mentions unfinished work in a sentence is not saved.
- It saves what Claude *said* is left. If Claude forgets to mention something, Leftovers doesn't know about it.
- It is tested on macOS with Node 18 and 22. Linux should work. Windows is untested.

A heading that it missed, or a list that it should have skipped? [Open an issue](https://github.com/ishanmalu/leftovers/issues) with the heading.

<details>
<summary><b>Development</b></summary>

There are no dependencies and no build step. The code is one file, [`scripts/leftovers.mjs`](scripts/leftovers.mjs).

```bash
node --test                      # run the tests
claude --plugin-dir .            # try your copy in a session
claude plugin validate .         # check the plugin files
```

</details>

## Side quest

Leftovers is one of my [side quests](https://ishanmalu.dev). It began as a feature of [Corral](https://github.com/ishanmalu/corral), a free Mac app for running all your coding agents in one place, where leftovers from every chat land on one task board.

[MIT](LICENSE) · by [Ishan Malu](https://ishanmalu.dev) · an independent project, not made or endorsed by Anthropic
