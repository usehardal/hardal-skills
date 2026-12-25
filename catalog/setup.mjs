import catalog from "../hardal-setup/setup.json" with { type: "json" };

// Accept one explicit workflow key. Never interpret caller input as a path.
export function selectSetupGuide(integration) {
  if (typeof integration !== "string" || !Object.hasOwn(catalog.workflows, integration)) {
    return { clarification: catalog.clarification };
  }
  return { ...catalog.workflows[integration] };
}
