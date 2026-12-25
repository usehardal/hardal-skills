import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync, mkdtempSync, mkdirSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { buildCatalog } from "../catalog/build.mjs";
import { releaseCatalog } from "../catalog/release.mjs";

function fixture(t) {
  const cwd = mkdtempSync(join(tmpdir(), "skills-fixture-"));
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  // A test run from a Git hook must not use the caller's index.
  const env = Object.fromEntries(Object.entries(process.env).filter(([key]) => !key.startsWith("GIT_")));
  const git = (...args) => execFileSync("git", args, { cwd, env, encoding: "utf8" });
  git("init", "-q", "--object-format=sha1");
  mkdirSync(join(cwd, "example/references"), { recursive: true });
  const write = (file, text) => writeFileSync(join(cwd, file), text);
  const commit = () => {
    git("add", ".");
    git("-c", "user.name=Fixture", "-c", "user.email=test@example.com", "commit", "-qm", "Fixture");
    return git("rev-parse", "HEAD").trim();
  };
  return { cwd, write, commit, read: revision => buildCatalog(revision, cwd) };
}

const skill = '---\nname: example\ndescription: Read a report.\nmetadata:\n  mcp-publish: "true"\n  mcp-requires: "reports-read"\n---\n[Guide](references/help.md)\n';

test("discovers added, changed and withdrawn skills at the requested commit", t => {
  const { cwd, write, commit, read } = fixture(t);
  mkdirSync(join(cwd, "hardal-setup/references"), { recursive: true });
  const setup = JSON.parse(readFileSync(new URL("../hardal-setup/setup.json", import.meta.url), "utf8"));
  const paths = [...new Set(Object.values(setup.workflows).map(item => item.reference))];
  for (const path of paths) write(path, "Setup instructions");
  write("hardal-setup/setup.json", JSON.stringify(setup, null, 2));
  write("hardal-setup/SKILL.md", [
    "---", "name: hardal-setup", "description: Setup fixture", "metadata:",
    '  mcp-publish: "true"', '  mcp-requires: "guidance"', '  mcp-setup: "setup.json"', "---",
    ...paths.map(path => "[Setup](" + path.slice("hardal-setup/".length) + ")"),
  ].join("\n"));
  write("example/SKILL.md", "---\nname: example\ndescription: Unpublished\n---\nLocal only");
  const first = commit();
  const initial = read(first);
  assert.deepEqual(initial.skills.map(item => item.name), ["hardal-setup"]);
  assert.deepEqual(Object.keys(initial.skills[0].setup.workflows), ["web", "mobile", "backend", "ai-visibility"]);
  assert.ok(initial.skills[0].references.every(path => path.endsWith(".md")));
  write("example/references/help.md", "Instructions");
  write("example/SKILL.md", skill);
  const added = commit();
  write("example/SKILL.md", skill.replace("a report", "the latest report"));
  assert.deepEqual(read(added).skills[0], {
    name: "example", description: "Read a report.", path: "example/SKILL.md",
    requires: ["reports-read"], references: ["example/references/help.md"],
  });
  assert.equal(read(commit()).skills[0].description, "Read the latest report.");
  write("example/SKILL.md", skill.replace('"true"', '"false"'));
  assert.deepEqual(read(commit()).skills, initial.skills);
  rmSync(join(cwd, "example"), { recursive: true });
  assert.deepEqual(read(commit()).skills, initial.skills);
  assert.deepEqual(read(first), initial);
  assert.equal(initial.schemaVersion, 1);
  assert.equal(initial.revision, first);
});

test("rejects invalid metadata and reference targets before emitting any result", t => {
  const { cwd, write, commit, read } = fixture(t);
  for (const value of [
    skill.replace("name: example", "name: duplicate"),
    skill.replace("metadata:", "metadata:\n  mcp-publish: \"false\""),
    skill.replace("reports-read", "reports-read,reports-read"),
    skill.replace('  mcp-requires: "reports-read"\n', ""),
    skill.replace("references/help.md", "references/../SKILL.md"),
    skill.replace("references/help.md", "references/run.sh"),
    skill,
  ]) {
    write("example/SKILL.md", value);
    const revision = commit();
    assert.throws(() => read(revision));
  }
  symlinkSync("../SKILL.md", join(cwd, "example/references/help.md"));
  const linked = commit();
  assert.throws(() => read(linked), /regular/);
  for (const input of ["HEAD", "--help", undefined]) assert.throws(() => read(input), /commit SHA/);
});

test("ignores local skills that merely mention MCP names", t => {
  const { cwd, write, commit, read } = fixture(t);
  mkdirSync(join(cwd, "mcp-review"));
  write("mcp-review/SKILL.md", "---\nname: mcp-review\ndescription: Run mcp-check.\n---\nLocal only");
  assert.deepEqual(read(commit()).skills, []);
});

test("rejects unsafe or duplicate setup keys and missing workflow references", t => {
  const { write, commit, read } = fixture(t);
  write("example/references/help.md", "Instructions");
  write("example/SKILL.md", skill.replace("\n---\n", '\n  mcp-setup: "setup.json"\n---\n'));
  const workflow = { guide: "https://docs.usehardal.com/setup/web", reference: "example/references/help.md",
    prerequisites: "Connect a domain.", requiredEvidence: "Verify an event." };
  for (const key of ["constructor", "prototype", "__proto__", "web"]) {
    const entry = key === "web" ? { ...workflow, reference: "example/references/missing.md" } : workflow;
    write("example/setup.json", JSON.stringify({ clarification: "Which source?", workflows: { [key]: entry } }, null, 2));
    const revision = commit();
    assert.throws(() => read(revision), /Invalid setup workflow/);
  }
  write("example/setup.json", '{"clarification":"a","clarification":"b","workflows":{}}');
  const duplicate = commit();
  assert.throws(() => read(duplicate), /canonical/);
});

test("a nested working directory still discovers the complete repository", t => {
  const { cwd, write, commit, read } = fixture(t);
  write("example/references/help.md", "Instructions");
  write("example/SKILL.md", skill);
  const revision = commit();
  assert.deepEqual(buildCatalog(revision, join(cwd, "example")), read(revision));
});

test("examples and comments never authorize Markdown references", t => {
  const { write, commit, read } = fixture(t);
  write("example/references/help.md", "Instructions");
  write("example/references/example.md", "Example only");
  const sample = "[Example](references/example.md)";
  write("example/SKILL.md", skill + [
    "```md", sample, "```", "~~~", sample, "~~~", "    " + sample,
    "![alt " + sample + "](image.png)", "hello@example.com www.example.com",
    "Sample `" + sample + "`", "<!--", sample, "-->", "!" + sample,
  ].join("\n"));
  assert.deepEqual(read(commit()).skills[0].references, ["example/references/help.md"]);
});

test("multiline code spans cannot publish links and prose resumes after the matching delimiter", t => {
  const { write, commit, read } = fixture(t);
  write("example/references/help.md", "Instructions");
  write("example/references/next.md", "More instructions");
  write("example/references/example.md", "Example only");
  write("example/SKILL.md", skill + [
    "Try `sample", "[Example](references/example.md)", "end`.",
    "Or ``another", "` [Missing](references/missing.md)", "end`` [Next](references/next.md)",
  ].join("\n"));
  assert.deepEqual(read(commit()).skills[0].references, ["example/references/help.md", "example/references/next.md"]);
});

test("escaped Markdown punctuation stays literal outside code spans", t => {
  const { write, commit, read } = fixture(t);
  write("example/references/help.md", "Instructions");
  for (const prose of [
    "\\` [Guide](references/help.md)",
    "\\` [Guide](references/help.md) \\`",
    "\\\\`[Example](references/missing.md)` [Guide](references/help.md)",
    "`escaped inside \\` [Guide](references/help.md)",
  ]) {
    write("example/SKILL.md", skill.replace("[Guide](references/help.md)", prose));
    assert.deepEqual(read(commit()).skills[0].references, ["example/references/help.md"]);
  }
});

test("unmatched backticks are literal and list continuation links are prose", t => {
  const { write, commit, read } = fixture(t);
  write("example/references/help.md", "Instructions");
  for (const prefix of ["A literal ` character.\n", "1. First step.\n\n    Read the "]) {
    write("example/SKILL.md", skill.replace("[Guide]", prefix + "[Guide]"));
    assert.deepEqual(read(commit()).skills[0].references, ["example/references/help.md"]);
  }
});

test("release snapshots follow approved additions, edits, withdrawals and reverts", t => {
  const { cwd, write, commit } = fixture(t);
  const guide = skill.replace("reports-read", "guidance");
  write("example/references/help.md", "Instructions");
  write("example/SKILL.md", guide);
  const first = commit();
  const initial = releaseCatalog(first, cwd);
  assert.equal(initial.skills.length, 1);
  assert.equal(initial.revision, first);
  write("example/SKILL.md", guide.replace("a report", "a chart"));
  assert.equal(releaseCatalog(commit(), cwd).skills[0].description, "Read a chart.");
  write("example/SKILL.md", guide.replace('"true"', '"false"'));
  assert.deepEqual(releaseCatalog(commit(), cwd).skills, []);
  write("example/SKILL.md", guide);
  const reverted = releaseCatalog(commit(), cwd);
  assert.notEqual(reverted.revision, first);
  assert.deepEqual(reverted.skills, initial.skills);
  write("example/SKILL.md", skill);
  const unsupported = commit();
  assert.throws(() => releaseCatalog(unsupported, cwd), /Unsupported capabilities/);
  write("example/SKILL.md", guide.replace("help.md", "missing.md"));
  const incomplete = commit();
  assert.throws(() => releaseCatalog(incomplete, cwd), /regular/);
  assert.deepEqual(releaseCatalog(first, cwd), initial);
});
