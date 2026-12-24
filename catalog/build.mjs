import { execFileSync } from "node:child_process";
import { pathToFileURL } from "node:url";

function check(ok, message) {
  if (!ok) throw new Error(message);
}

// Publication uses a deliberately small, single-line subset of skill frontmatter.
// An ordinary local skill without the opt-in marker stays out of the catalog.
function metadata(text, path) {
  const [header, ...body] = text.replaceAll("\r\n", "\n").split("\n---\n");
  if (!/^\s*mcp-[a-z-]+:/m.test(header)) return;
  const [start, nameLine, descriptionLine, group, ...fields] = header.split("\n");
  const name = /^name: ([a-z0-9]+(?:-[a-z0-9]+)*)$/.exec(nameLine)?.[1];
  const description = /^description: (\S.*)$/.exec(descriptionLine)?.[1];
  check(start === "---" && group === "metadata:" && body.join("").trim(), "Invalid or empty skill: " + path);
  check(name && name.length <= 64 && path === name + "/SKILL.md", "Mismatched skill name: " + path);
  check(description && !description.includes(": "), "Invalid skill description: " + path);
  const options = new Map();
  for (const line of fields) {
    const field = /^  mcp-(publish|requires|setup): "([^"]+)"$/.exec(line);
    check(field && !options.has(field[1]), "Invalid or duplicate metadata: " + path);
    options.set(field[1], field[2]);
  }
  check(["true", "false"].includes(options.get("publish")), "Invalid publication flag: " + path);
  const requires = options.get("requires")?.split(",");
  check(requires?.every(key => /^[a-z]+(-[a-z]+)*$/.test(key)) &&
    new Set(requires).size === requires.length, "Invalid capabilities: " + path);
  check(!options.has("setup") || options.get("setup") === "setup.json", "Invalid setup path");
  if (options.get("publish") === "true") return { name, description, path, requires, hasSetup: options.has("setup") };
}

function setupData(raw, references) {
  const data = JSON.parse(raw);
  // Canonical JSON also rejects duplicate keys that JSON.parse would silently overwrite.
  check(JSON.stringify(data, null, 2) === raw.trim(), "Expected canonical setup JSON");
  const nonempty = value => typeof value === "string" && value.trim().length > 0;
  check(nonempty(data.clarification) && data.workflows && Object.keys(data.workflows).length &&
    Object.keys(data).length === 2, "Invalid setup metadata");
  for (const [key, workflow] of Object.entries(data.workflows)) {
    check(/^[a-z]+(-[a-z]+)*$/.test(key) && !["constructor", "prototype"].includes(key) &&
      Object.keys(workflow).length === 4 && nonempty(workflow.guide) &&
      /^https:\/\/docs\.usehardal\.com\/setup\/[a-z0-9-]+(?:\/[a-z0-9-]+)*$/.test(workflow.guide) &&
      references.includes(workflow.reference) && nonempty(workflow.prerequisites) &&
      nonempty(workflow.requiredEvidence), "Invalid setup workflow: " + key);
  }
  return data;
}

// Only inline links in prose can opt a file into retrieval.
function* guideLinks(text) {
  let fence;
  let span;
  let comment = false;
  for (const line of text.split(/\r?\n/)) {
    if (fence) {
      if (fence.test(line)) fence = undefined;
      continue;
    }
    const marker = !comment && !span && /^ {0,3}(`{3,}|~{3,})/.exec(line)?.[1];
    if (marker) {
      fence = new RegExp("^ {0,3}" + marker[0] + "{" + marker.length + ",}\\s*$");
      continue;
    }
    if (!comment && !span && /^( {4}|\t)/.test(line)) continue;
    const prose = /\\[\\`\[!<]|<!--|(`+)|(!?)\[[^\]]*\]\(([^)]+)\)/g;
    let offset = 0;
    while (offset < line.length) {
      if (span || comment) {
        // Backslashes have no escape semantics inside code or comments.
        const close = span ? /`+/g : /-->/g;
        close.lastIndex = offset;
        const end = close.exec(line);
        if (!end) break;
        offset = close.lastIndex;
        if (span && end[0] !== span) continue;
        span = undefined;
        comment = false;
        continue;
      }
      prose.lastIndex = offset;
      const match = prose.exec(line);
      if (!match) break;
      offset = prose.lastIndex;
      const [token, ticks, image, link] = match;
      if (ticks) span = ticks;
      else if (token === "<!--") comment = true;
      else if (link && !image) yield link;
    }
  }
  check(!span, "Unclosed inline code in published skill");
}

export function buildCatalog(revision, cwd = process.cwd()) {
  check(typeof revision === "string" && /^[a-f0-9]{40}$/.test(revision), "Expected a full commit SHA");
  const env = { ...process.env };
  for (const key of ["GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"]) delete env[key];
  const git = (...args) => execFileSync("git", ["--no-replace-objects", ...args], { cwd, env, encoding: "utf8" });
  check(git("cat-file", "-t", revision).trim() === "commit", "Expected a commit");
  const files = new Map();
  for (const row of git("ls-tree", "--full-tree", "-rz", revision).split("\0")) {
    if (row) files.set(row.slice(row.indexOf("\t") + 1), row.split(" ", 1)[0]);
  }
  function read(path) {
    check(files.get(path) === "100644", "Expected a regular, non-executable file: " + path);
    return git("cat-file", "blob", revision + ":" + path);
  }

  const skills = [];
  for (const path of [...files.keys()].sort()) {
    if (!/^[^/]+\/SKILL\.md$/.test(path)) continue;
    const text = read(path);
    const info = metadata(text, path);
    if (!info) continue;
    const { hasSetup, ...skill } = info;
    const references = new Set();
    for (const link of guideLinks(text.replaceAll("\r\n", "\n").split("\n---\n").slice(1).join("\n---\n"))) {
      if (/^(https:\/\/|#|scripts\/[a-zA-Z0-9_-]+\.[a-z]+$)/.test(link)) continue;
      const relative = link.split("#")[0];
      check(/^references\/(?:[a-zA-Z0-9_-]+\/)*[a-zA-Z0-9_-]+\.md$/.test(relative), "Invalid reference in " + path);
      const target = skill.name + "/" + relative;
      check(read(target).trim(), "Empty reference: " + target);
      references.add(target);
    }
    skill.references = [...references].sort();
    if (hasSetup) skill.setup = setupData(read(skill.name + "/setup.json"), skill.references);
    skills.push(skill);
  }
  return { schemaVersion: 1, revision, skills };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  console.log(JSON.stringify(buildCatalog(process.argv[2]), null, 2));
}
