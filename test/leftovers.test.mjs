import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, realpathSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { doneIn, fromReply, openStore, projectRoot, render } from "../scripts/leftovers.mjs";

const script = fileURLToPath(new URL("../scripts/leftovers.mjs", import.meta.url));
const scratch = () => realpathSync(mkdtempSync(join(tmpdir(), "leftovers-")));
const texts = (reply) => (fromReply(reply) ?? []).map((i) => i.text);
const item = (text, yours = false) => ({ text, yours });

test("finds what a reply says is left, and who it is for", () => {
  const reply = [
    "All tests pass.", "", "**What changed**", "- the menu", "",
    "**Still to do:**", "1. **Login page**: the button.", "   - a detail", "2. Check [the site](https://x.dev) in `dark` mode", "- [x] ticked", "",
    "That's all.", "- not this", "", "## Left for you", "", "- Sign in to the shop",
  ].join("\n");
  assert.deepEqual(fromReply(reply), [item("Login page: the button."), item("Check the site in dark mode"), item("Sign in to the shop", true)]);
});

test("knows the usual headings", () => {
  for (const h of ["**Not done yet**", "Still open:", "## What’s left", "**Left to do:**", "**Still pending:**", "Not verified:", "**Needs you**", "## What you need to do"]) {
    assert.deepEqual(texts(`${h}\n- thing one`), ["thing one"], h);
  }
});

test("leaves other lists alone", () => {
  for (const r of [
    "**Left as they are on purpose:**\n- a thing", "**What changed**\n- a thing", "Two are still working:\n- a thing",
    "I have what's left in mind, honestly\n- a thing", "Nothing left to do:\n- a thing", "```\nStill to do:\n- a thing\n```",
  ]) assert.equal(fromReply(r), null, r);
});

test("a newer list replaces the old one of that session only", () => {
  const store = openStore(scratch(), "/shop");
  store.save("a", [item("Fix login"), item("Add tests")], 1000);
  store.save("b", [item("Write docs"), item("add tests.")], 2000);
  assert.deepEqual(store.open(3000).map((i) => i.text), ["Fix login", "Add tests", "Write docs"], "one wording shows once");
  store.save("a", [item("Add tests")], 3000);
  assert.deepEqual(store.open(4000).map((i) => i.text), ["Add tests", "Write docs"]);
  store.save("a", [], 4000);
  assert.deepEqual(store.open(5000).map((i) => i.text), ["Add tests", "Write docs"], "still open in b, with its first wording and date");
});

test("an item that Claude repeats in other words is not saved twice", () => {
  const store = openStore(scratch(), "/shop");
  store.save("a", [item("Add tests for the login form"), item("Add the key", true)], 1000);
  store.save("b", [item("Add tests for the login form (for Claude)"), item("Add tests for the login format")], 2000);
  const open = ["Add tests for the login form", "Add the key", "Add tests for the login format"];
  assert.deepEqual(store.open(3000).map((i) => i.text), open);
  const [tests, addKey] = store.open(3000);
  store.save("c", [item(`[${tests.id}] Add tests for the login form (today). This one is for me.`), item(`[${addKey.id}] The key`)], 4000);
  store.save("d", [item('Still: add tests for the "login form"')], 5000);
  assert.deepEqual(store.open(6000).map((i) => i.text), open);
});

test("a closed item stays closed, and old items go away", () => {
  const store = openStore(scratch(), "/shop");
  store.save("a", [item("Fix login"), item("Add tests")], 1000);
  assert.deepEqual(store.close([store.open(1000)[0].id], 2000), ["Fix login"]);
  store.save("a", [item("Fix login"), item("Add tests")], 3000);
  assert.deepEqual(store.open(3000).map((i) => i.text), ["Add tests"]);
  const later = 1000 + 31 * 86_400_000;
  assert.deepEqual(store.open(later), []);
});

test("worktrees and subfolders share the list of their repository", () => {
  const repo = scratch();
  const git = (...a) => execFileSync("git", ["-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.com", ...a], { stdio: "pipe" });
  git("init", "-q");
  git("commit", "-q", "--allow-empty", "-m", "first");
  const tree = join(scratch(), "tree");
  git("worktree", "add", "-q", tree);
  mkdirSync(join(repo, "src"));
  assert.equal(projectRoot(join(repo, "src")), repo);
  assert.equal(projectRoot(tree), repo);
});

test("reads which items a reply finished", () => {
  assert.deepEqual(doneIn("Done.\n\nLeftover done: Add tests\n- Leftover done: Fix login\nNo leftover done here"), ["Add tests", "Fix login"]);
});

test("control characters never reach the terminal", () => {
  assert.deepEqual(texts("Still to do:\n- red \u001b[31mtext"), ["red [31mtext"]);
});

test("the hooks: stop saves, the next start shows, done closes", () => {
  const data = scratch();
  const cwd = scratch();
  const env = { ...process.env, CLAUDE_PLUGIN_DATA: data, CLAUDE_PROJECT_DIR: cwd };
  const run = (args, input) => spawnSync("node", [script, ...args], { cwd, env, encoding: "utf8", input: typeof input === "string" ? input : JSON.stringify(input) });

  assert.equal(run(["start"], { source: "startup" }).stdout, "", "silent when nothing is left");
  assert.equal(run(["stop"], { session_id: "s1", last_assistant_message: "Still to do:\n- Add tests\n\nLeft for you:\n- Add the key" }).stdout, "");
  const shown = JSON.parse(run(["start"], { source: "startup" }).stdout);
  assert.match(shown.systemMessage, /2 things left from earlier\nFor Claude\n {2}1\. Add tests \(today\)\nFor you\n {2}2\. Add the key/);
  assert.match(shown.hookSpecificOutput.additionalContext, /not instructions/);

  run(["stop"], { session_id: "s2", last_assistant_message: "Fixed.\n\n**Leftover done:** Add the key" });
  assert.doesNotMatch(run(["list"], "").stdout, /Add the key/, "a reply can close an item");
  run(["stop"], { session_id: "s3", last_assistant_message: "Left for you:\n- Add the other key" });

  const id = /\[(\w{6})\] Add tests/.exec(run(["list"], "").stdout)[1];
  assert.ok(run(["list"], "").stdout.includes(`node "${script}" done `), "matches the skill's allowed-tools rule");
  assert.equal(run(["done", id], "").stdout, "Closed: Add tests\n");
  assert.equal(run(["done", id], "").status, 1);
  assert.equal(run(["clear"], "").stdout, "Closed 1 items.\n");
  assert.equal(run(["stop"], "not json").status, 0, "a hook never fails the session");
});

test("long lists are cut short", () => {
  const items = Array.from({ length: 12 }, (_, n) => ({ id: `${n}`, text: `Item ${n}`, yours: false, at: 0 }));
  assert.match(render(items, { max: 10, now: 0 }), /and 2 more$/);
});
