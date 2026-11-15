# Components Reference

Components are the reusable UI elements combined to build a screen. **Max 50 components per screen.** Each component is an object in a screen's `layout.children` (or inside a `Form`, `If`, or `Switch`). Most string parameters accept dynamic binding, e.g. `"text": "${data.text}"`.

## Table of contents

- [Text: Heading / Subheading / Body / Caption](#text)
- [RichText](#richtext)
- [TextInput / TextArea](#textentry)
- [CheckboxGroup](#checkbox)
- [RadioButtonsGroup](#radio)
- [Dropdown](#dropdown)
- [Footer](#footer)
- [OptIn](#optin)
- [EmbeddedLink](#embeddedlink)
- [DatePicker](#datepicker)
- [CalendarPicker](#calendarpicker)
- [Image](#image)
- [If](#if)
- [Switch](#switch)
- [Data-source (Dropdown/Checkbox/Radio) static vs dynamic](#datasource)
- [Newer components (quick note)](#newer)
- [Version-gating quick table](#versions)

---

## Text components {#text}

Four levels: `TextHeading`, `TextSubheading`, `TextBody`, `TextCaption`. All require `type` and `text`. Text may not be empty or blank.

| Component | `type` | Extra params | Char limit |
| --- | --- | --- | --- |
| Heading | `TextHeading` | `visible` | 80 |
| Subheading | `TextSubheading` | `visible` | 80 |
| Body | `TextBody` | `font-weight` {bold,italic,bold_italic,normal}, `strikethrough`, `markdown` (≥5.1), `visible` | 4096 |
| Caption | `TextCaption` | `font-weight`, `strikethrough`, `markdown` (≥5.1), `visible` | 409 |

`visible` defaults to `true` and accepts a dynamic boolean. Example:

```json
{ "type": "TextHeading", "text": "${data.title}", "visible": "${data.show_title}" }
```

**Markdown in TextBody/TextCaption (≥ 5.1):** set `"markdown": true` to enable bold `**`, italic `*`, strikethrough `~~`, links, and lists inside the text.

```json
{ "type": "TextBody", "markdown": true, "text": ["This text is ~~***really important***~~"] }
```

---

## RichText {#richtext}

**Min version: 5.1.** For large, richly formatted text (terms of service, policies, agreements) without the length/format limits of basic text. Uses a subset of standard Markdown.

```json
{ "type": "RichText", "text": ["# Heading", "Paragraph one", "- bullet", "**bold** and *italic*"] }
```

`text` is a string **or** array of strings (each array item ≈ a block/paragraph). `visible` optional (default true).

Supported syntax: `# h1` → renders as TextHeading, `## h2` → TextSubheading (h3–h6 render as body). Paragraphs = separate array items or blank lines. `**bold**`, `*italic*`, `~~strikethrough~~`. Ordered (`1.`) and unordered (`-` / `+`) single-level lists. Links `[text](url)`. **Inline base64 images only** (`![alt](data:image/png;base64,...)` — external URLs not supported). Tables with `|` and `---`. Column width is driven by header content length.

Syntax support across components:

| Syntax | RichText | TextBody | TextCaption |
| --- | --- | --- | --- |
| `# Heading` / `## Subheading` | ✅ | ❌ | ❌ |
| `**bold**` `*italic*` `~~strike~~` | ✅ | ✅ | ✅ |
| lists, links | ✅ | ✅ | ✅ |
| base64 images, tables | ✅ | ❌ | ❌ |

Rule of thumb: if text must sit alongside other components, use TextBody/TextCaption with `markdown`. For a big standalone document, use RichText.

---

## Text entry: TextInput / TextArea {#textentry}

### TextInput

| Parameter | Notes |
| --- | --- |
| `type` **(req)** | `"TextInput"` |
| `label` **(req)** | ≤ 20 chars |
| `name` **(req)** | field name for `${form.name}` / payloads |
| `input-type` | {text, number, email, password, passcode, phone} |
| `pattern` | regex string the value must match (≥ 6.2; text/number/password/passcode only; **requires `helper-text`**) |
| `required` | dynamic boolean |
| `min-chars` / `max-chars` | strings; `max-chars` default 80 |
| `helper-text` | ≤ 80 chars |
| `visible` | default true |
| `init-value` | only outside a Form (≥ 4.0) |
| `error-message` | only outside a Form (≥ 4.0), ≤ 30 chars |

### TextArea

| Parameter | Notes |
| --- | --- |
| `type` **(req)** | `"TextArea"` |
| `label` **(req)** | ≤ 20 chars |
| `name` **(req)** | |
| `required` | |
| `max-length` | string; default 600 |
| `helper-text` | ≤ 80 chars |
| `enabled` | dynamic boolean |
| `visible` | default true |
| `init-value` / `error-message` | only outside a Form (≥ 4.0) |

---

## CheckboxGroup {#checkbox}

Multiple selection from a list. Requires `type`, `data-source`, `name`. From 4.0 `label` is required.

| Parameter | Notes |
| --- | --- |
| `data-source` **(req)** | array of option objects (see [data-source](#datasource)) |
| `name` **(req)** | |
| `label` | req from 4.0; ≤ 30 chars |
| `min-selected-items` / `max-selected-items` | ints |
| `required`, `enabled`, `visible` | |
| `description` | ≥ 4.0; ≤ 300 chars |
| `on-select-action` | trigger `data_exchange` on change |
| `init-value` (array<string>) / `error-message` | outside a Form, ≥ 4.0 |
| `media-size` | {regular, large}, ≥ 5.0 |

Option limits: title ≤ 30, description ≤ 300, metadata ≤ 20 chars; 1–20 options.

---

## RadioButtonsGroup {#radio}

Single selection. Same parameter set and limits as CheckboxGroup (no min/max-selected-items). `type`: `"RadioButtonsGroup"`. `init-value` is a single value.

---

## Dropdown {#dropdown}

Single selection from a dropdown. Requires `type`, `label`, `data-source`.

| Parameter | Notes |
| --- | --- |
| `label` **(req)** | ≤ 20 chars |
| `data-source` **(req)** | option array |
| `name` | |
| `required`, `enabled`, `visible` | |
| `on-select-action` | |
| `init-value` / `error-message` | outside a Form |

Limits: title ≤ 30, description ≤ 300, metadata ≤ 20 chars; 1 to 200 options (100 if any option has an image).

---

## Footer {#footer}

The screen's primary action button. **One Footer per screen, and it must be the last child.** Requires `type`, `label`, `on-click-action`.

| Parameter | Notes |
| --- | --- |
| `label` **(req)** | ≤ 35 chars |
| `on-click-action` **(req)** | `navigate` / `data_exchange` / `complete` |
| `left-caption` / `center-caption` / `right-caption` | ≤ 15 chars. Use left+right, OR center alone — never all three |
| `enabled` | dynamic boolean |

---

## OptIn {#optin}

A consent checkbox. Requires `type`, `label`, `name`. **Max 5 per screen.** Content ≤ 120 chars.

| Parameter | Notes |
| --- | --- |
| `label` **(req)** | the consent text |
| `name` **(req)** | |
| `required` | |
| `on-click-action` | fires on "Read more"; allowed: `data_exchange`, `navigate`, and (≥ 6.0) `open_url`. "Read more" only appears when this is set |
| `visible` | |
| `init-value` (boolean) | outside a Form, ≥ 4.0 |

---

## EmbeddedLink {#embeddedlink}

Inline tappable link. Requires `type`, `text`, `on-click-action`. **Max 2 per screen.** Text ≤ 25 chars, non-empty.

Allowed actions: `data_exchange`, `navigate`, and (≥ 6.0) `open_url`.

---

## DatePicker {#datepicker}

Single date input. Requires `type`, `label`, `name`. Label ≤ 40, helper/error ≤ 80.

| Parameter | Notes |
| --- | --- |
| `min-date` / `max-date` | **≥ 5.0:** `"YYYY-MM-DD"` strings (timezone-independent — use this). **Before 5.0:** millisecond-timestamp strings, timezone-sensitive (only safe when business and users share a timezone) |
| `unavailable-dates` | array of dates to block |
| `helper-text`, `enabled`, `visible` | |
| `on-select-action` | `data_exchange` only |
| `init-value` / `error-message` | outside a Form, ≥ 4.0 |

Prefer version ≥ 5.0 so dates are timezone-independent. On the pre-5.0 timestamp scheme, convert local midnight to a UTC millisecond timestamp — this is a frequent source of off-by-one-day bugs.

---

## CalendarPicker {#calendarpicker}

**Min version: 6.1.** Full calendar; single date or a date range. Requires `type`, `name`, `label`.

| Parameter | Notes |
| --- | --- |
| `mode` | {single, range}; default single. In range mode, `label`/`helper-text`/`required`/`init-value`/`error-message` take `{"start-date":..., "end-date":...}` objects |
| `title` / `description` | range mode only; ≤ 80 / ≤ 300 |
| `min-date` / `max-date` | `"YYYY-MM-DD"` |
| `unavailable-dates` | array of `"YYYY-MM-DD"` |
| `include-days` | subset of {Mon..Sun}; e.g. weekdays only |
| `min-days` / `max-days` | range mode: min/max span |
| `on-select-action` | `data_exchange` only; payload is `"YYYY-MM-DD"` (single) or `{start-date,end-date}` (range) |

---

## Image {#image}

Requires `type`, `src` (base64). **Max 3 images per screen**, ≈ 300 KB each recommended; formats JPEG/PNG.

| Parameter | Notes |
| --- | --- |
| `src` **(req)** | base64 of the image |
| `width` / `height` | ints |
| `scale-type` | `cover` or `contain` (default contain) |
| `aspect-ratio` | default 1 |
| `alt-text` | accessibility |

When using `contain`, set explicit height/width/aspect-ratio — on Android a default height of 400 can add unwanted spacing.

---

## If {#if}

**Min version: 4.0.** Conditional rendering. Requires `type`, `condition`, `then`; `else` optional (but see Footer rule).

```json
{
  "type": "If",
  "condition": "${form.opt_in} && (${data.count} > 0)",
  "then": [ { "type": "TextBody", "text": "Thanks!" } ],
  "else": [ { "type": "TextBody", "text": "Please opt in." } ]
}
```

`then`/`else` hold arrays of components (most components allowed, including nested `If` up to 3 deep). Condition must resolve to a boolean and contain at least one dynamic value (`${data...}` or `${form...}`); it can't be only literals, and can't be empty.

**Operators:** `()`, `==`, `!=`, `&&`, `||`, `!` (booleans), `>`, `>=`, `<`, `<=` (numbers). Both sides of a comparison must share a type and at least one side must be dynamic.

**Footer inside If:** a Footer may only be at the first level of an `If` (not in a nested `If`). If a Footer is in `then`, it must also be in `else` (so `else` becomes mandatory), and no Footer may exist outside the `If` (max 1 per screen).

---

## Switch {#switch}

**Min version: 4.0.** Renders one branch based on a value. Requires `type`, `value`, `cases`. `cases` maps string keys to arrays of components and cannot be empty.

```json
{
  "type": "Switch",
  "value": "${data.status}",
  "cases": {
    "paid":    [ { "type": "TextBody", "text": "Paid" } ],
    "pending": [ { "type": "TextBody", "text": "Pending" } ]
  }
}
```

---

## Data-source: static vs dynamic {#datasource}

`Dropdown`, `CheckboxGroup`, and `RadioButtonsGroup` take a `data-source` array of option objects.

Option object (before 5.0): `{ id, title, description?, metadata?, enabled? }`.
Option object (5.0+): also `{ image (base64), alt-text, color (6-digit hex) }`.

**Static** — hardcode the array:

```json
{ "type": "Dropdown", "name": "topic", "label": "Topic",
  "data-source": [ { "id": "sales", "title": "Sales" }, { "id": "support", "title": "Support" } ] }
```

**Dynamic** — bind to a declared data field, and define that field in the screen `data` with typed `items` and a concrete `__example__`:

```json
"data": {
  "topic_options": {
    "type": "array",
    "items": { "type": "object", "properties": { "id": {"type":"string"}, "title": {"type":"string"} } },
    "__example__": [ { "id": "sales", "title": "Sales" } ]
  }
}
```
```json
{ "type": "Dropdown", "name": "topic", "label": "Topic", "data-source": "${data.topic_options}" }
```

WebP images in options are unsupported on iOS before 14.

---

## Newer components (quick note) {#newer}

The paste above documents the core set. Meta has added more in later versions — reach for these only when the user targets the matching version, and confirm exact params against Meta's live Components reference:

- `PhotoPicker`, `DocumentPicker` — media upload (≥ 4.0). See Meta's media_upload guide.
- `NavigationList` (≥ 6.2), `ChipsSelector` (≥ 6.3), `ImageCarousel` (≥ 7.1).

---

## Version-gating quick table {#versions}

Using a component/feature below its minimum version fails validation.

| Feature | Min Flow JSON version |
| --- | --- |
| Core Text, TextInput/TextArea, Checkbox/Radio/Dropdown, Footer, OptIn, EmbeddedLink, Image, DatePicker | 2.1 (baseline) |
| `data_api_version` / endpoint model | 3.0 |
| `success` on terminal screen | 3.1 |
| `If`, `Switch`, optional Form, `init-value`/`error-message` outside Form, cross-screen `${screen...}`, PhotoPicker/DocumentPicker | 4.0 |
| Images/colors in `data-source`, DatePicker `YYYY-MM-DD` | 5.0 |
| `RichText`, markdown in TextBody/TextCaption, sensitive fields | 5.1 |
| `update_data`, `open_url`, `on-unselect-action`, nested expressions | 6.0 |
| `CalendarPicker` | 6.1 |
| `TextInput` `pattern`, `NavigationList` | 6.2 |
| `ChipsSelector` | 6.3 |
| `label-variant` | 7.0 |
| `ImageCarousel` | 7.1 |
| Current recommended | 7.3 |
