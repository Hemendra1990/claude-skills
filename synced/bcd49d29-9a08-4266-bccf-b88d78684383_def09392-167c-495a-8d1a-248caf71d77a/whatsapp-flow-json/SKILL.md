---
name: whatsapp-flow-json
description: >-
  Build, validate, review, or explain WhatsApp Flows (Meta Flow JSON) — the interactive
  screens sent inside WhatsApp messages. Use this skill whenever the user mentions a
  WhatsApp Flow, Flow JSON, a WA/WhatsApp flow screen, Meta flow design, flow components
  (TextInput, Dropdown, CheckboxGroup, RadioButtonsGroup, DatePicker, CalendarPicker,
  RichText, OptIn, Footer, Form, If/Switch), flow actions (navigate, data_exchange,
  complete, update_data, open_url), a flow endpoint / data channel, routing_model, or a
  terminal/success screen — even if they don't say the words "Flow JSON" and just describe
  an interactive WhatsApp form, booking screen, survey, sign-up, or lead-gen experience.
  Also use it to check existing Flow JSON for errors (character limits, required fields,
  version gating, max components, Footer/If rules) or to answer questions about components,
  parameters, and version support.
---

# WhatsApp Flow JSON

WhatsApp Flows are structured, interactive screens rendered inside a WhatsApp chat — sign-up forms, appointment booking, surveys, lead capture, and similar. Their definition is a single JSON document called **Flow JSON**. This skill helps you build that JSON from a description, validate or review existing JSON, and answer questions about the spec.

Meta ships **two** independent version numbers that are easy to confuse. Keep them straight from the start:

- **Flow JSON `version`** (top-level) — the *client/schema* version, currently `2.1` → `7.3`. It gates which components, actions, and features are legal. **There is no 1.0.**
- **`data_api_version`** (top-level) — the *server endpoint* contract version, currently only `"3.0"`. Present only when the Flow calls an endpoint.

## First: figure out which job you're doing

The user will want one of four things. Read the request and pick:

1. **Generate** — turn a description ("a booking flow that asks for a date then shows time slots") into valid Flow JSON.
2. **Validate** — check existing Flow JSON against the rules and report problems (character limits, required fields, version gating, max components, Footer/If rules, undeclared `${data}` bindings).
3. **Review** — a softer validate: point out correctness issues *and* suggest UX/structure improvements, better version choice, cleaner data models.
4. **Explain** — answer a question about a component, parameter, limit, or version without necessarily producing JSON.

These blend together (generating well requires validating as you go), but knowing the primary goal tells you what to lead with.

## Always resolve the target version

Do not silently assume a version. Before generating or validating, establish the Flow JSON `version`, because it changes what's legal.

- If the user states a version, use it.
- If they don't, infer from the features they need (e.g. they want a calendar range picker → needs ≥ 6.1; markdown terms-of-service text → RichText, ≥ 5.1) and briefly confirm: *"I'll target 7.3 (latest) unless you need to support older app versions — that OK?"*
- When there's no signal at all, default to **latest stable (7.3)** and say so in one line. Newer versions are strictly more capable; the only reason to go lower is compatibility with old WhatsApp client versions, which the user would know about.

When validating someone else's JSON, read the `version` field they wrote and hold them to *that* version's rules — flag any component/feature they used that their declared version doesn't support.

## The mental model (read before generating)

A Flow JSON is `{ version, [data_api_version], [routing_model], screens: [...] }`. Everything hangs off screens.

- Each **screen** has an `id`, a `layout` (always `{ "type": "SingleColumnLayout", "children": [...] }`), an optional `data` model, and flags like `terminal` / `success`.
- **Exactly one screen must be terminal** (`"terminal": true`). Its `Footer` ends the flow — with a `complete` action (static flows) or a `data_exchange` that returns `SUCCESS` (endpoint flows).
- **Components** live in `children`. Max **50 per screen**. Inputs can sit directly in the layout (Flow JSON ≥ 4.0) or be wrapped in a **`Form`** (required before 4.0).
- **Data binding** uses three namespaces: `${form.x}` (a user's current input inside a Form), `${data.x}` (dynamic data from a `navigate` payload or an endpoint response — must be declared in the screen's `data`), and `${screen.x}` (a standalone component's value). Get these wrong and validation fails.
- **Static vs endpoint flow** is the biggest structural fork. A static flow navigates client-side with `navigate` and carries data in payloads; no `data_api_version`, no `routing_model`. An endpoint flow sets `data_api_version: "3.0"`, needs a `routing_model`, and lets your server decide the next screen and inject data via `data_exchange`. Choose deliberately — see `references/flow-structure.md`.

## Reference files — load what the task needs

Don't try to hold the whole spec in your head. These files are the source of truth; open the ones relevant to the task.

- **`references/components.md`** — every component (Text, RichText, TextInput/TextArea, CheckboxGroup, RadioButtonsGroup, Dropdown, DatePicker, CalendarPicker, OptIn, Footer, EmbeddedLink, Image, If, Switch, media upload), their parameters, character limits, and the minimum version each needs. Open this whenever you place or check a component.
- **`references/flow-structure.md`** — top-level keys, screen object, layout, Form, all actions (`navigate`, `data_exchange`, `complete`, `update_data`, `open_url`), the data model and binding namespaces, `routing_model`, terminal/success screens, and static-vs-endpoint guidance.
- **`references/endpoint.md`** — the data-exchange endpoint contract: what WhatsApp POSTs (`INIT`/`BACK`/`data_exchange`/`ping`), what your server must return, the `SUCCESS`/close response, and error handling. Open this only for endpoint (dynamic) flows.
- **`references/templates.md`** — complete, copy-ready Flow JSON for the common shapes: single-screen form, two-screen navigate, and a dynamic endpoint booking flow. Start here when generating — adapt a template rather than building from a blank file.
- **`references/validation.md`** — the consolidated checklist: every character limit, per-screen component cap, version-gating table, Footer/If rules, and the classic gotchas. Run through this before returning generated JSON and use it as the rubric when validating.

## Generating — the workflow

1. **Clarify scope if it's genuinely ambiguous**, but don't over-ask. The two things that most change the output are: does it need a server endpoint (dynamic data / server-side validation) or is it self-contained, and what version to target. Infer both when you reasonably can.
2. **Pick the closest template** from `references/templates.md` and adapt it.
3. **Build screen by screen.** For each screen: choose components (checking limits and version in `references/components.md`), wire the data model (`data` with `__example__` for anything dynamic), and set the action on the Footer. Keep `${form.x}` references inside their Form; declare every `${data.x}` you read.
4. **Ensure exactly one terminal screen** with a completing Footer, and — for endpoint flows — a `routing_model` where every path reaches it and the entry screen has no inbound edges.
5. **Self-validate** against `references/validation.md` before presenting. Actually check character counts and version gating; these are the most common real failures.
6. **Deliver the JSON as a file** (`.json`) so the user can drop it into the Flow Builder, and give a one or two line summary of the structure and the version you targeted. If you assumed anything (version, static-vs-endpoint), state it plainly.

## Validating / reviewing — the workflow

1. Read the declared `version` (and whether `data_api_version` is present).
2. Walk `references/validation.md` as a rubric. Check, concretely: max 50 components/screen; exactly one terminal screen with a `complete` (or `SUCCESS`) Footer; one Footer per screen and it's last; character limits on every text/label/helper/error; per-screen caps (≤ 5 OptIn, ≤ 2 EmbeddedLink, ≤ 3 Image); every component allowed at the declared version; every `${data.x}` declared in that screen's `data`; `${form.x}` only used inside its Form; `routing_model` present and coherent iff it's an endpoint flow.
3. Report findings grouped as **errors** (will fail validation / break at runtime) vs **warnings/suggestions** (UX, maintainability, version choice). Cite the specific rule for each. Offer a corrected version when the fixes are clear.

## Output conventions

- Produce Flow JSON as an actual `.json` file and deliver it, rather than only pasting it inline — the user's next step is loading it into Meta's Flow Builder.
- Use real, sensible `__example__` values in data models; the Builder preview depends on them.
- Prefer clarity over cleverness in the JSON: declare data models fully, name screens in SCREAMING_SNAKE_CASE, and keep payload keys explicit (avoid the reserved keys `version`, `screen`, `data`, `flow_token`, `action`).
