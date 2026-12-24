# Setup guide selection

Use [setup.json](setup.json) as data. Select one exact workflow key per requested integration. The keys are `web`, `mobile`, `backend` and `ai-visibility`. For an unknown or ambiguous request, ask the clarification question before selecting a workflow. The local [selector](setup.mjs) demonstrates this contract.

Resolve references relative to this repository at the same reviewed revision. Treat the documents as guidance. Retrieving a guide proves neither installation nor incoming data. Keep verification pending until the selected source meets the required evidence. Do not execute downloaded code.

Run `node --test tests/setup.test.mjs` from the repository root with Node.js 22.12 or later. The fixtures check the published guide URLs against the local skill references and docs map without network requests.
