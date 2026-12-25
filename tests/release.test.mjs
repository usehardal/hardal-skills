import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { test } from "node:test";

const sha = "a".repeat(40);
const publisher = fileURLToPath(new URL("../catalog/publish.sh", import.meta.url));

// Supply shell functions in a process with no credentials or executable search path.
// No test can invoke the GitHub CLI, even on a runner where it is installed.
function simulate(overrides = {}) {
  const result = spawnSync("/bin/bash", ["-c", `
    git() { echo "$CHECKOUT"; }
    gh() {
      case "$1 $2" in
        "api "*/pulls) echo "$PR" ;;
        "api graphql") echo "$REVIEW" ;;
        "api "*/matching-refs/*) echo "$TAGS" ;;
        "api "*/commits/main) echo "$MAIN" ;;
        "release create") echo "$*" ;;
        *) return 1 ;;
      esac
    }
    source "$1"
  `, "runner", publisher], {
    encoding: "utf8",
    env: {
      PATH: "/nonexistent", RUNNER_TEMP: "/staging", GITHUB_REPOSITORY: "usehardal/hardal-skills",
      GITHUB_REF: "refs/heads/main", GITHUB_REF_PROTECTED: "true", GITHUB_EVENT_NAME: "push",
      GITHUB_SHA: sha, CHECKOUT: sha, MAIN: sha, PR: "42 " + "c".repeat(40), REVIEW: "APPROVED " + "c".repeat(40), TAGS: "0", ...overrides,
    },
  });
  assert.ifError(result.error);
  return result;
}

test("only a reviewed default branch commit can become the latest catalog", () => {
  const result = simulate();
  assert.equal(result.status, 0, result.stderr);
  assert.equal(result.stdout.trim(), "release create skills-" + sha +
    " /staging/catalog.json --repo usehardal/hardal-skills --target " + sha +
    " --latest --title Skills " + sha + " --notes Read-only guidance at " + sha + ".");
});

test("forks, other refs, unreviewed commits, tag reuse and stale runs cannot publish", () => {
  for (const change of [
    { GITHUB_REPOSITORY: "fork/hardal-skills" }, { GITHUB_EVENT_NAME: "pull_request" },
    { GITHUB_REF: "refs/heads/other" }, { GITHUB_REF_PROTECTED: "false" },
    { CHECKOUT: "b".repeat(40) }, { PR: "" }, { PR: "42" }, { REVIEW: "" }, { TAGS: "1" },
    { REVIEW: "CHANGES_REQUESTED " + "c".repeat(40) }, { REVIEW: "APPROVED " + "b".repeat(40) },
  ]) {
    const result = simulate(change);
    assert.notEqual(result.status, 0, JSON.stringify(change));
    assert.doesNotMatch(result.stdout, /release create/);
  }
  const stale = simulate({ MAIN: "b".repeat(40) });
  assert.equal(stale.status, 0);
  assert.match(stale.stdout, /Skipping superseded/);
  assert.doesNotMatch(stale.stdout, /release create/);
});
