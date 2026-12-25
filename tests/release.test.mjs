import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const sha = "a".repeat(40);
const workflow = readFileSync(new URL("../.github/workflows/catalog.yml", import.meta.url), "utf8");
const [build, publish] = workflow.split("\n  publish:\n");
function script(job) {
  return job.split("run: |\n")[1].split(/\n(?=      - |  [a-z]+:)/)[0].replace(/^          /gm, "");
}

test("approval precedes checkout and only an isolated publisher can write", () => {
  assert.ok(build.includes("latestOpinionatedReviews"));
  assert.ok(build.indexOf("latestOpinionatedReviews") < build.indexOf("actions/checkout"));
  assert.doesNotMatch(build, /: write/);
  assert.ok(build.includes('test "$(git rev-parse HEAD)" = "$GITHUB_SHA"'));
  assert.match(publish, /needs: build/);
  assert.match(publish, /contents: write/);
  assert.doesNotMatch(publish, /actions\/checkout|npm |node |bash catalog/);
  assert.match(publish, /needs.build.outputs.artifact/);
});

// Supply shell functions in a process with no credentials or executable search path.
// No test can invoke the GitHub CLI, even on a runner where it is installed.
function simulate(overrides = {}) {
  const result = spawnSync("/bin/bash", ["-c", `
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
    ${script(build)}
    ${script(publish)}
  `, "runner"], {
    encoding: "utf8",
    env: {
      PATH: "/nonexistent", RUNNER_TEMP: "/staging", GITHUB_REPOSITORY: "usehardal/hardal-skills",
      GITHUB_REF: "refs/heads/main", GITHUB_REF_PROTECTED: "true", GITHUB_EVENT_NAME: "push",
      GITHUB_SHA: sha, MAIN: sha, PR: "42 " + "c".repeat(40), REVIEW: "APPROVED " + "c".repeat(40), TAGS: "0", ...overrides,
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
    { PR: "" }, { PR: "42" }, { REVIEW: "" }, { TAGS: "1" },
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
