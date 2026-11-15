# Validation Checklist

Use this as the rubric when validating/reviewing, and run through it before returning any generated Flow JSON. Grouped by category. Items marked **ERROR** fail validation or break at runtime; items marked **WARN** are UX/maintainability.

## Structure

- **ERROR** — Valid JSON; top-level has `version` (string) and `screens` (array).
- **ERROR** — Exactly **one** terminal screen (`"terminal": true`).
- **ERROR** — Terminal screen's Footer ends the flow: `complete` (static) or `data_exchange` returning `SUCCESS` (endpoint). Not `navigate`.
- **ERROR** — Every screen `layout` is `{ "type": "SingleColumnLayout", "children": [...] }`.
- **ERROR** — Screen `id`s unique; none named `SUCCESS`. ≤ 8 screens.
- **ERROR** — Serialized JSON ≤ 10 MB.

## Components per screen

- **ERROR** — ≤ 50 components per screen.
- **ERROR** — ≤ 1 Footer per screen, and it's the **last** child.
- **ERROR** — ≤ 5 OptIn, ≤ 2 EmbeddedLink, ≤ 3 Image per screen.
- **ERROR** — Every required param present (e.g. Footer needs `label` + `on-click-action`; TextInput needs `label` + `name`; Dropdown/Checkbox/Radio need `data-source`).
- **ERROR** — From version 4.0, CheckboxGroup/RadioButtonsGroup `label` is required.

## Character limits

- **ERROR** — TextHeading ≤ 80, TextSubheading ≤ 80, TextBody ≤ 4096, TextCaption ≤ 409. None empty/blank.
- **ERROR** — TextInput/TextArea: label ≤ 20, helper-text ≤ 80, error-message ≤ 30.
- **ERROR** — Checkbox/Radio/Dropdown: label ≤ 30 (Dropdown label ≤ 20), option title ≤ 30, description ≤ 300, metadata ≤ 20.
- **ERROR** — Footer: label ≤ 35, captions ≤ 15. OptIn content ≤ 120. EmbeddedLink text ≤ 25.
- **ERROR** — DatePicker/CalendarPicker: label ≤ 40, helper/error ≤ 80; CalendarPicker title ≤ 80, description ≤ 300.

## Data binding

- **ERROR** — Every `${data.x}` a screen reads is declared in that screen's `data` (with `__example__` for previews).
- **ERROR** — `${form.x}` is used only inside the Form that declares input `x`.
- **ERROR** — Every `navigate` payload key is declared in the **target** screen's `data`.
- **ERROR** — Payloads don't use reserved keys: `version`, `screen`, `data`, `flow_token`, `action`.
- **WARN** — `__example__` values are realistic (they drive the Builder preview).

## Version gating

- **ERROR** — No component/feature used below its minimum version (see the table in `components.md`). Common trips: `RichText`/markdown < 5.1; `If`/`Switch`/optional-Form < 4.0; `CalendarPicker` < 6.1; `TextInput` `pattern` < 6.2; `update_data`/`open_url` < 6.0; images in `data-source` < 5.0.
- **ERROR** — When validating, hold the JSON to the version it declares, not the latest.

## If / Switch

- **ERROR** — `If.condition` resolves to a boolean and contains ≥ 1 dynamic value; not only literals; not empty. `then` non-empty.
- **ERROR** — Footer inside `If` only at first level; if in `then` it must also be in `else` (so `else` required); no Footer outside the `If`.
- **ERROR** — Nested `If` ≤ 3 deep.
- **ERROR** — `Switch.cases` non-empty.

## Endpoint flows only

- **ERROR** — If any screen uses `data_exchange`, top-level has `data_api_version: "3.0"` and a `routing_model`.
- **ERROR** — Conversely, a static flow has neither `data_api_version` nor `routing_model`.
- **ERROR** — `routing_model`: keys are screen ids; ≤ 10 successors each; terminal maps to `[]`; exactly one entry screen (no inbound edges); every path reaches the terminal; no self-references.
- **WARN** — Endpoint `TextInput`/`pattern` with regex has a `helper-text` (required when `pattern` is set).

## DatePicker timezones

- **WARN** — For DatePicker below version 5.0 (millisecond-timestamp scheme), dates are timezone-sensitive; only safe when business and users share a timezone. Prefer ≥ 5.0 (`YYYY-MM-DD`).

## Reviewing extras (WARN / suggestions)

- Version choice: is the declared version the lowest that supports the features used, or the latest for new builds? Flag mismatch.
- Static-vs-endpoint fit: is a static flow trying to show live/fetched data (should be an endpoint), or an endpoint flow doing only fixed navigation (could be static)?
- Data model hygiene: fields declared but never bound, or bound but never declared.
- UX: overly long single screens (approaching 50 components), missing helper text on constrained inputs, unlabeled required fields.
