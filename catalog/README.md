# Discover published skills

Run from the repository root using Node.js 22.12 or later and Git.

```sh
npm ci --ignore-scripts
node --test tests/*.test.mjs
node catalog/build.mjs "$(git rev-parse HEAD)" > catalog.json
```

Provide a trusted, reviewed 40-character commit SHA. The builder reads committed blobs at that revision and ignores working tree edits. To validate the release locally, run `node catalog/release.mjs "$(git rev-parse HEAD)"`. The release check also runs on pull requests. Only `guidance` is currently supported for publication.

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

## Publish and consume

The release workflow runs on pushes to protected `main` in `usehardal/hardal-skills`. The read-only job verifies the merged PR and approval on its final head before checkout, then runs tests and builds the complete JSON asset. A separate runner with Contents write downloads that artifact by ID without checking out or executing repository code. It skips superseded commits and refuses existing tags. No release runs from a pull request.

Reserve this repository's **Latest** release for skills. Enable GitHub release immutability in repository settings to protect published tags and assets. A tag alone is not proof of a trusted revision.

1. Discover the current release at `https://github.com/usehardal/hardal-skills/releases/latest/download/catalog.json`.
2. Verify the release tag `skills-<sha>` and expected full commit independently before accepting the catalog. A pinned asset is at `https://github.com/usehardal/hardal-skills/releases/download/skills-<sha>/catalog.json`.
3. Fetch only declared Markdown paths from `https://raw.githubusercontent.com/usehardal/hardal-skills/<sha>/<path>` using that same verified SHA. Recheck permissions and reject missing or mismatched files. An empty skills array withdraws all guidance.

GitHub CLI stages the asset in a draft before publishing. A failed build or upload leaves the previous public release available. Inspect any failed draft and tag before retrying. Never overwrite a published tag. To roll back, revert the skill change through a reviewed PR to `main`. The workflow publishes the restored content under a fresh SHA without requiring an MCP deployment.
