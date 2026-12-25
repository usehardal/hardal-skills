import { pathToFileURL } from "node:url";
import { buildCatalog } from "./build.mjs";

// The builder validates paths, metadata and setup workflows from this commit's blobs.
// Only capabilities supported by the MCP consumer can appear in a release.
export function releaseCatalog(revision, cwd = process.cwd()) {
  const catalog = buildCatalog(revision, cwd);
  if (catalog.schemaVersion !== 1 || catalog.revision !== revision) {
    throw new Error("Incompatible skills catalog");
  }
  for (const skill of catalog.skills) {
    if (skill.requires.length !== 1 || skill.requires[0] !== "guidance") {
      throw new Error("Unsupported capabilities for " + skill.name);
    }
  }
  return catalog;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  console.log(JSON.stringify(releaseCatalog(process.argv[2]), null, 2));
}
