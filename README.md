# ui-libraries

![Claude and Codex connected to sixteen UI libraries](assets/header.jpg)

An [agent skill](https://agentskills.io) that makes your AI coding agent build UI from component libraries instead of writing components from scratch. It is one `SKILL.md` folder in the open skills format, so it works in Claude Code, Codex, Cursor and any other agent that reads skills.

Left alone, an AI agent hand-builds a toast, a dropdown or a drawer with default styling and broken keyboard behavior, then paints the app in the same cream page, single accent color and soft rounded cards as every other AI-built app. This skill changes both habits:

- **Every component has a source.** The agent lists each UI job, looks it up in the project's own design system first, then in a catalog of 30+ vetted libraries, and writes a manifest before it writes code. A job with no row in the manifest does not go in the code.
- **Hand-building is the exception.** A component gets built by hand only when the project, the foundation's registry, the matching specialist library and 21st.dev all come up empty, and the file has to say so on its first line.
- **The theme is sourced too.** On a new project the colors, type, radius and shadows come from your brand, a shadcn preset or a published theme. The agent adjusts it and never mixes a palette of its own.
- **An audit script checks the diff.** It flags raw `<button>` and `<input>` tags, click handlers on `div`s, hand-rolled dialogs and menus, primitives imported straight into feature code, and hard-coded colors, radii and fonts.

![Close-ups from four apps built with the skill](assets/components.jpg)

## Install

With the [skills CLI](https://github.com/vercel-labs/skills), which installs it for whichever agents you pick (Claude Code, Codex, Cursor, OpenCode and more):

```bash
npx skills@latest add griffinwooldridge/ui-libraries -g
```

To target one agent, add `-a` with its name, for example `-a codex` or `-a claude-code`. Leave off `-g` to install it into the current project only.

Or copy the folder into your agent's skills directory yourself. For Claude Code:

```bash
git clone https://github.com/griffinwooldridge/ui-libraries ~/.claude/skills/ui-libraries
```

The audit script needs Python 3.9 or later and uses only the standard library. There is nothing else to set up.

Optional, and recommended: the skill hands motion decisions (easing, duration, what moves and what stays still) to [Emil Kowalski's skills](https://github.com/emilkowalski/skills) when they are installed.

```bash
npx skills@latest add emilkowalski/skills
```

It also uses the [Mobbin](https://mobbin.com) and [21st.dev](https://21st.dev) MCP servers for references and component search when your agent has them connected, and works without them.

## Use

The skill loads on its own when you ask your agent to build or change visible UI. You can also ask for it by name, which in Claude Code is a slash command:

> /ui-libraries build the billing settings page

In an existing app it reads the project first and builds with the design system already there, whatever the framework. A MUI app gets MUI, and a heavily restyled shadcn app gets its own tokens and variants.

On a new project it picks a foundation and specialist libraries by the kind of product:

| Product | Foundation | Signature pieces | Standout moment |
|---|---|---|---|
| Dashboard, analytics, admin | shadcn/ui, or BoardUI on Next.js | shadcn charts, tables and sidebar, Dice UI data grids, NumberFlow on KPIs | None. The data display carries it |
| AI chat, agent, copilot | shadcn/ui | shadcn's chat set, affectUI, Beautiful UI, Kokonut UI, OrbUI for voice | The empty or first-run state |
| Landing page, marketing site | shadcn/ui | Tailark sections, Magic UI bento grids and device mocks | Exactly one, from React Bits, Skiper UI, Aceternity UI, ShitUI or Magic UI |
| Consumer app, onboarding | shadcn/ui | Bencho and ShitUI for the interaction people repeat | One playful interaction per flow |

Every reply ends with the manifest (one row per UI job, with its source and install command), the theme's source, the references used, any declared exceptions and the library files it edited.

## What's inside

| File | Job |
|---|---|
| `SKILL.md` | The rules: read the project, list the jobs, look each one up, install without overwriting, make it one system, check the result |
| `references/libraries.md` | One entry per library: what it is for, how it installs, how well it fits a shadcn project, what is free and what to watch for. Plus a pick-by-job table, theme sources and re-token recipes |
| `scripts/audit.py` | A text scan for hand-built UI. Reads `.tsx`, `.jsx`, `.ts`, `.js`, `.vue`, `.svelte` and `.astro` |
| `tests/test_audit.py` | 51 regression cases for the audit |

### The audit

Run it from a project root, using the path where your agent keeps the skill (`~/.claude/skills/ui-libraries` for a global Claude Code install, `.agents/skills/ui-libraries` for a project install with the skills CLI):

```bash
python3 ~/.claude/skills/ui-libraries/scripts/audit.py
```

To check only the lines you changed since a commit:

```bash
python3 ~/.claude/skills/ui-libraries/scripts/audit.py --changed --base <commit>
```

It prints the foundation, the primitive layer and the library folders it found, then the findings. Exit 0 means nothing matched, 1 means findings, 2 means it could not run. `--vendor <folder>` marks an extra folder as library source, and `--json` gives machine-readable output.

It is a text scan that trusts the library folders, so it is advisory. It cannot see a widget made only of `div`s or a component that was installed and never styled.

### The exception comment

A hand-built component starts with one line that says what it is and where the agent looked. The audit reads it and rejects anything looser.

```tsx
// ui-libraries: hand-built - seat map picker; checked shadcn registry, Dice UI, 21st.dev
```

## Test builds

I ran the skill in Claude Code on five empty folders with a one-paragraph brief each and no brand. These are the results from the final version. None of them declared a hand-built exception, and the audit came back clean on all five.

**Dashboard.** shadcn/ui with the tweakcn `vercel` theme.

![Dashboard KPI cards and revenue chart](assets/dashboard.jpg)

![Orders table with a row menu open](assets/dashboard-orders.jpg)

**Agent workspace.** shadcn/ui `nova` preset. The agent stops before a risky action and shows what will change.

![Approval step in the agent workspace](assets/agent-workspace.jpg)

**AI support chat.** shadcn/ui chat set, `nova` preset.

![Support chat answer with a knowledge-base search](assets/chat.jpg)

![Support chat answer with a code block and the composer](assets/chat-code.jpg)

**Landing page.** shadcn/ui `nova` preset, one React Bits background.

![Landing page hero](assets/landing-page.jpg)

![Landing page pricing section](assets/landing-pricing.jpg)

**Habit tracker.** shadcn/ui `maia` preset, one Bencho interaction.

![Habit tracker onboarding and today view](assets/habit-tracker.jpg)

I also ran it once in Codex CLI, installed with `npx skills add -a codex`, on a small change to the dashboard (an export menu with a toast). The prompt did not name the skill. Codex read it on its own, ran the audit before and after, built the menu from the project's own dropdown, button and toast, and the audit came back clean. Cursor and other agents should behave the same way, and I have not tested them.

## Limits

- Tested in Claude Code (five full builds) and Codex CLI (one small change). Other agents that read `SKILL.md` folders are untested.
- With no brand in the brief, the skill picks a neutral theme and one accent. The results are clean and consistent, and they look like well-made shadcn apps. Give it a brand or ask for character if you want more identity.
- The library entries were read from each library's docs in December 2026. These libraries change monthly, so the skill tells the agent to dry-run every install before trusting an entry.
- The catalog is React. On Vue, Svelte and other stacks the process is the same and the app's existing system still wins, but the catalog has less to offer.
- Paid components stay paid. The skill tells the agent to say so and use the closest free one, and never to rebuild a paid component from its demo.

## Where the catalog comes from

The libraries are the ones from my UI libraries videos and posts:

- [UI Libraries for Claude Code (Ban the AI Look)](https://www.youtube.com/watch?v=zsCGS-Yzjnw)
- [The Best React UI Component Libraries in 2026, and How to Pick One](https://griffinwooldridge.com/blog/best-react-ui-component-libraries)
- [6 React UI Libraries for Animation, Dashboards and AI Agents](https://griffinwooldridge.com/blog/react-ui-libraries-animation-dashboards-ai-agents)

The write-up of this skill, with the test builds, is on my blog: [UI Libraries: A Free Agent Skill That Makes AI Build With Component Libraries](https://griffinwooldridge.com/blog/ui-libraries-claude-skill).

## License

MIT. Each library in the catalog has its own license and pricing, noted in its entry.
