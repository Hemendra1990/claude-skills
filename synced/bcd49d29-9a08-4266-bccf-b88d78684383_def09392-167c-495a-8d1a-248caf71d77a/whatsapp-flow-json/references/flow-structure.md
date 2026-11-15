# Flow Structure Reference

The whole Flow is one JSON object. This file covers everything *around* the components: top-level keys, screens, layout, Form, actions, data binding, routing, and the static-vs-endpoint decision.

## Top-level object

```json
{
  "version": "7.3",
  "data_api_version": "3.0",
  "routing_model": { "SIGN_UP": ["DETAILS"], "DETAILS": [] },
  "screens": [ /* screen objects */ ]
}
```

| Key | Required | Notes |
| --- | --- | --- |
| `version` | **yes** | Flow JSON schema version string, e.g. `"7.3"`. Not a number. Gates features. |
| `screens` | **yes** | Array of screen objects. Up to 8 screens. |
| `data_api_version` | endpoint flows only | `"3.0"`. Its presence means "this flow talks to a server endpoint." Omit for static flows. |
| `routing_model` | endpoint flows only | Directed graph of allowed screen transitions. Omit for static flows. |

Serialized Flow JSON must be ≤ 10 MB.

## Screen object

```json
{
  "id": "DETAILS",
  "title": "Your details",
  "terminal": false,
  "success": true,
  "refresh_on_back": false,
  "sensitive": ["email"],
  "data": { /* data model */ },
  "layout": { "type": "SingleColumnLayout", "children": [ /* components */ ] }
}
```

| Property | Required | Meaning |
| --- | --- | --- |
| `id` | **yes** | Unique within the flow. `SUCCESS` is reserved — don't use it as a custom id. Referenced by `navigate` and `routing_model`. Convention: SCREAMING_SNAKE_CASE. |
| `layout` | **yes** | Always `{ "type": "SingleColumnLayout", "children": [...] }`. |
| `title` | no | Top-bar text. |
| `terminal` | no (bool) | Marks the end screen. Must contain a Footer that ends the flow. Exactly one terminal screen per flow. |
| `success` | no (bool) | On a terminal screen: did the journey succeed? Default true. (≥ 3.1) |
| `refresh_on_back` | no (bool) | If true, pressing Back into this screen re-calls the endpoint with a `BACK` action to refresh data. |
| `data` | no | The screen's data model — declares every `${data.x}` field it can bind (see below). |
| `sensitive` | no (array) | Input names to mask in the chat recap. (≥ 5.1) |

## Layout

Only one layout type exists: `SingleColumnLayout`. Its `children` array holds the components (max 50), typically ending in a `Footer`.

## Form

A `Form` groups inputs so their values collect under one namespace, read as `${form.<field>}`.

```json
{
  "type": "Form",
  "name": "signup_form",
  "init-values": { "first_name": "John", "opt_in": true },
  "error-messages": { "email": "Enter a valid email" },
  "children": [ /* inputs + Footer */ ]
}
```

- `name` — the form namespace. A child named `email` is `${form.email}`.
- `init-values` — map of initial values; can be static or `"${data.init_values}"`.
- `error-messages` — map of per-field errors; usually `"${data.errors}"` from the endpoint.

**Form is optional from 4.0 onward.** Before 4.0 every input had to be inside a Form. From 4.0 you can place inputs directly in the layout and use per-component `init-value`/`error-message` and read a value via `${screen.<component>.value}`.

| | Inside a Form | Standalone (≥ 4.0) |
| --- | --- | --- |
| initial value | Form `init-values` map | component `init-value` |
| error | Form `error-messages` map | component `error-message` |
| read value | `${form.field}` | `${screen.component.value}` |

## Actions

Actions attach via `on-click-action` (buttons/Footer/links), `on-select-action` (pickers/selects), or `on-unselect-action` (≥ 6.0). Every action has a `name`.

### navigate — client-side move to another screen
```json
{ "name": "navigate", "next": { "type": "screen", "name": "TARGET_ID" }, "payload": { "carry": "${form.x}" } }
```
`payload` becomes the target screen's `${data.*}` — every key must be declared in the target's `data`. Use `{}` if nothing to pass. Never put `navigate` on a terminal screen.

### data_exchange — call the endpoint
```json
{ "name": "data_exchange", "payload": { "date": "${form.date}", "step": "choose_slot" } }
```
The server response decides the next screen and its data. Requires `data_api_version` + `routing_model`. Avoid reserved payload keys (`version`, `screen`, `data`, `flow_token`, `action`).

### complete — end a (static) flow
```json
{ "name": "complete", "payload": { "email": "${form.email}" } }
```
Ends the flow; the payload is delivered to your business via the completion webhook (`nfm_reply`). Must be on a terminal screen's Footer. Keep the payload small (no large base64).

### update_data — mutate current-screen state (≥ 6.0)
```json
{ "name": "update_data", "payload": { "states": "${data.states_by_country[form.country]}" } }
```
Client-side only; updates the current screen's data without navigating or hitting the server. For cascading/dependent inputs and show/hide logic.

### open_url — open a link (≥ 6.0)
```json
{ "name": "open_url", "url": "https://example.com/terms" }
```
Only `name` + `url` (no payload). Used on `EmbeddedLink`, `OptIn`.

## Data model & binding

Declare each dynamic field in the screen's `data`, JSON-Schema-style, with a mandatory `__example__` (powers the Builder preview):

```json
"data": {
  "first_name": { "type": "string", "__example__": "Ada" },
  "slots": {
    "type": "array",
    "items": { "type": "object", "properties": { "id": {"type":"string"}, "title": {"type":"string"} } },
    "__example__": [ { "id": "1", "title": "10:00" } ]
  }
}
```

Types: `string`, `number`, `boolean`, `object`, `array`. **Undeclared fields can't be bound** — a `${data.x}` with no matching declaration fails validation.

Three namespaces:

| Reference | Source |
| --- | --- |
| `${data.x}` | screen data model — filled by a `navigate` payload or an endpoint response |
| `${form.x}` | current value of input `x` inside a Form (only resolves within that Form) |
| `${screen.x}` | standalone component value (`${screen.comp.value}`) or cross-screen (`${screen.SCREEN.form.field}`, ≥ 4.0) |

## routing_model (endpoint flows)

Directed graph gating server-driven navigation. The endpoint may only send the user to a screen listed as a successor of the current one.

```json
"routing_model": { "SIGN_UP": ["DETAILS", "LOGIN"], "LOGIN": ["DETAILS"], "DETAILS": ["SUMMARY"], "SUMMARY": [] }
```

Rules: keys are screen ids, values are forward-reachable screen ids (≤ 10 per screen). Terminal screen maps to `[]`. Exactly one entry screen (no inbound edges). Every path must reach the terminal screen. No self-references (except refresh/BACK). Omit `routing_model` entirely for static flows.

## Terminal & success

- Exactly one screen with `"terminal": true`.
- Its Footer ends the flow: `complete` (static) or a `data_exchange` whose endpoint returns `"screen": "SUCCESS"` (endpoint).
- `success` (default true) flags whether that terminal counts as a successful outcome.
- `SUCCESS` is a reserved/implicit end-state id — don't name a custom screen `SUCCESS`.

## Static vs endpoint flow — choose deliberately

| | Static (no endpoint) | Endpoint (dynamic) |
| --- | --- | --- |
| `data_api_version` | absent | `"3.0"` |
| endpoint URI | none | required (public HTTPS + encryption key) |
| `routing_model` | omit | required |
| navigation | `navigate` actions, data carried in payloads | server returns next `screen` + `data` per `data_exchange` |
| data | on-device input + static content | server can inject/validate dynamically |
| termination | Footer `complete` | endpoint returns `SUCCESS` |

Use static when everything the flow needs is known up front and collected on-device (contact forms, simple surveys, fixed multi-step wizards). Use an endpoint when you must fetch live data (available slots, inventory, prices), validate server-side, or branch based on server logic. Endpoint flows also require the encryption/health-check setup in `endpoint.md`.
