<p align="center">
  <a href="https://usehardal.com/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://imge.usehardal.com/cdn/logo/new/svg/hnav0hronsb1fttdnmph.svg?raw=1">
      <source media="(prefers-color-scheme: light)" srcset="https://imge.usehardal.com/cdn/logo/new/svg/ptlior6hfvknmblekenh.svg?raw=1">
      <img src="https://imge.usehardal.com/cdn/logo/new/svg/ptlior6hfvknmblekenh.svg?raw=1" alt="Hardal" width="180">
    </picture>
  </a>
</p>

# hardal-skills

Agent skills for working with Hardal.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

![hardal-setup: Set up and verify Hardal analytics with your AI agent](assets/hardal-setup.png)

`hardal-setup` guides your agent through installing, verifying, and troubleshooting Hardal for the integration you choose.

[`hardal-setup-debug`](hardal-setup-debug/SKILL.md) guides your agent through read-only diagnosis of an existing Hardal setup.

| Workflow | What the skill covers |
| --- | --- |
| Web Analytics | Connect the collection domain, install the tracker or Shopify app, wire consent and business events, and verify `page_view`. |
| Mobile and backend | Send an app or server event over HTTP and confirm it appears in the intended source. |
| AI Visibility | Forward eligible page requests from your CDN or server and verify a recognized crawler visit. |
| Troubleshooting | Diagnose DNS, HTTPS, Content Security Policy, missing events, and Setup Status issues. |

## Install in Codex

Clone this repository and copy the skill folder into your Codex skills directory.

```bash
git clone https://github.com/usehardal/hardal-skills.git
cd hardal-skills
mkdir -p "$HOME/.agents/skills/hardal-setup"
cp -R hardal-setup/. "$HOME/.agents/skills/hardal-setup/"
```

For a single project, copy the `hardal-setup` folder into that project's `.agents/skills/` directory. Keep `SKILL.md`, `references/`, and `scripts/` together. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

## Use the skill

Open the project you want to work on in Codex and mention `$hardal-setup` in your prompt.

> Use $hardal-setup to add Hardal Web Analytics to this Next.js app. Check the existing consent setup and tell me how to verify the first page view.

> Use $hardal-setup to troubleshoot why our AI Visibility source is still waiting for data.

In the [Hardal dashboard](https://app.hardal.ai), open **Manage → Configuration** for the intended source. For DNS, have the **Host** and **Target** ready. For sender installation, use the collection URL, **Tenant ID**, **Source ID**, and the generated snippet for your platform. Keep credentials out of prompts and Git.

## Check an existing setup

The optional helper uses Bash and `curl`. Install `dig` to compare the public CNAME with the expected target. From the `hardal-skills` checkout, replace these example hostnames with the **Host** and **Target** from Hardal Setup.

```bash
bash hardal-setup/scripts/check_setup.sh measure.example.com \
  --expected-cname target.example.net --check-tracker
```

This checks DNS, HTTPS, and the web tracker response. The Agent Events test sends a synthetic POST only when you pass `--probe-agent-events`. Confirm data receipt separately in the intended Hardal report. [Verification guide](hardal-setup/references/verify-troubleshoot.md)

## Repository contents

- [Skill instructions](hardal-setup/SKILL.md)
- [Setup and troubleshooting references](hardal-setup/references/)
- [Shell helper](hardal-setup/scripts/check_setup.sh)
- [Hardal documentation](https://docs.usehardal.com/)
- [MIT license](LICENSE)

## Links

- [Hardal documentation](https://docs.usehardal.com)
- [Hardal website](https://usehardal.com)
- [Report an issue](https://github.com/usehardal/hardal-skills/issues)
