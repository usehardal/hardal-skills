# Discover published skills

Run from the repository root using Node.js 22.12 or later and Git.

```sh
npm ci --ignore-scripts
node --test tests/*.test.mjs
node catalog/build.mjs "$(git rev-parse HEAD)" > catalog.json
```

Provide a trusted, reviewed 40-character commit SHA. The builder reads committed blobs at that revision and ignores working tree edits. A release job should run the reviewed builder from the same commit and publish only on exit code zero. No publication job runs here.

## Opt in a skill

Place `SKILL.md` one directory below the root. The directory must match the skill name. Use the following single-line frontmatter format, including the order of the first three fields. The description is a plain scalar without a colon followed by a space. Publication metadata values are double-quoted strings.

```markdown
---
name: example
description: Explain a setup check.
metadata:
  mcp-publish: "true"
  mcp-requires: "guidance"
---

Read the [guide](references/guide.md).
```

Commit the referenced Markdown in the same skill. Use Markdown links to regular files below `references/`. The builder ignores code examples, images, anchors, external HTTPS links and local script links. It never runs skill code. Only cataloged Markdown paths are eligible for retrieval. Keep private content out of published skills.

Use comma-separated capability names without spaces for `mcp-requires`. `guidance` denotes read-only instructions. Consumers must decline unsupported capabilities and check their own permissions. A skill cannot grant access. Omit publication metadata for local-only skills. Set `mcp-publish` to `"false"` or remove the skill to withdraw it in the next build.

## Output

The JSON object contains `schemaVersion` (1), `revision` and a sorted `skills` array. Each entry contains `name`, `description`, `path`, `requires` and sorted `references`. Resolve all paths at that same revision. Invalid publication metadata, missing files and symlink references fail the build.

The optional `mcp-setup: "setup.json"` field embeds the skill's setup file as `setup`. Use [hardal-setup/setup.json](../hardal-setup/setup.json) as the format example. Two-space JSON as produced by `JSON.stringify(value, null, 2)` is required to catch duplicate keys. Each workflow points to a listed Markdown reference and specifies a public guide, prerequisites and verification evidence.

The [local setup example](setup.mjs) selects an exact workflow key or asks for clarification. Keep the setup pending until its evidence is confirmed for the intended source.
