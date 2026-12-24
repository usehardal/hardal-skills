import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { selectSetupGuide } from "../catalog/setup.mjs";

const docs = readFileSync(new URL("../hardal-setup/references/docs-map.md", import.meta.url), "utf8");
const fixtures = [
  ["web", "web", "tracker-install", ["page_view", "Engagement → Events", "business event"]],
  ["mobile", "mobile", "server-mobile", ["app test event", "occurrence time", "parameters", "app session"]],
  ["backend", "api", "server-mobile", ["server test event", "occurrence time", "parameters", "session", "Commerce"]],
  ["ai-visibility", "ai-visibility", "ai-visibility", ["recognized crawler", "Last Events", "path", "pending"]],
];

for (const [integration, page, reference, evidence] of fixtures) {
  test(integration + " selects a published guide with source-specific verification", () => {
    const result = selectSetupGuide(integration);
    assert.deepEqual(Object.keys(result).sort(), ["guide", "prerequisites", "reference", "requiredEvidence"]);
    assert.equal(result.guide, "https://docs.usehardal.com/setup/" + page);
    assert.equal(result.reference, "hardal-setup/references/" + reference + ".md");
    const text = readFileSync(new URL("../" + result.reference, import.meta.url), "utf8");
    assert.ok(docs.includes("| " + result.guide + " |"));
    assert.ok(text.includes(result.guide));
    assert.ok(result.prerequisites.includes("collection domain"));
    for (const term of ["source", ...evidence]) {
      assert.ok(result.requiredEvidence.includes(term), term);
    }
  });
}

test("ambiguous or unrecognized requests return only a clarification", () => {
  for (const input of [undefined, null, "", "desktop", ["web"], "web or mobile", "constructor", "__proto__", "../scripts/check_setup.sh"]) {
    const result = selectSetupGuide(input);
    assert.deepEqual(Object.keys(result), ["clarification"]);
    assert.match(result.clarification, /Web Analytics.*mobile.*backend.*AI Visibility\?$/);
  }
});
