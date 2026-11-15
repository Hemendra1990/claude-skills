# Endpoint (Data-Exchange) Reference

Open this only for **endpoint (dynamic) flows** — those with `data_api_version: "3.0"` and a `routing_model`. Static flows don't use any of this.

When a flow has an endpoint configured, WhatsApp makes an **encrypted HTTPS POST** to your business endpoint at key moments. You decrypt (AES-GCM key RSA-wrapped with your public key, plus request-signature validation), act, and return an **encrypted** response. The shapes below are the *decrypted* bodies.

## Request: what WhatsApp POSTs

```json
{
  "version": "3.0",
  "action": "data_exchange",
  "screen": "APPOINTMENT",
  "data": { "date": "2026-08-01" },
  "flow_token": "OPAQUE_TOKEN"
}
```

| Field | Meaning |
| --- | --- |
| `version` | endpoint protocol version = `data_api_version` (`"3.0"`). Distinct from Flow JSON `version`. |
| `action` | what triggered the call (below) |
| `screen` | screen the user is on / submitting from (not meaningful for `INIT`/`ping`) |
| `data` | the payload; the `${form.*}`/`payload` values the screen sent. For `INIT`, the `data` passed when the flow was launched |
| `flow_token` | the token you assigned when sending the flow; correlate it to a user/order |

### action values

| action | Fires when | You return |
| --- | --- | --- |
| `INIT` | flow opens and its first screen is served dynamically | first `screen` + `data` |
| `data_exchange` | user submits a screen whose action is `data_exchange` | next `screen` + `data`, or `SUCCESS`, or same screen + error |
| `BACK` | user presses Back into a screen with `refresh_on_back: true` | that `screen` + refreshed `data` |
| `ping` | Meta health check | `{ "data": { "status": "active" } }` |
| *(error notify)* | the client hit a render/processing error and reports it | `{ "data": { "acknowledged": true } }` |

## Response: what your endpoint returns

Every normal response:

```json
{
  "version": "3.0",
  "screen": "NEXT_SCREEN_ID",
  "data": { "slots": [ { "id": "s1", "title": "10:00" } ] }
}
```

- `version` — **required.** Omitting it is the single most common runtime bug: HTTP 200 but the client shows an empty/broken screen.
- `screen` — id of the next screen (must exist and be reachable per `routing_model`), or `"SUCCESS"` to finish.
- `data` — must satisfy the target screen's declared `data` model.

### Stay on the same screen with an error

Return the same `screen` and include an error, **plus every other field that screen expects** (or its components break):

```json
{
  "version": "3.0",
  "screen": "APPOINTMENT",
  "data": {
    "error_message": "That time is no longer available.",
    "slots": [ { "id": "s1", "title": "10:00" } ]
  }
}
```

For per-field errors, the screen's Form reads `"error-messages": "${data.error_messages}"` and you return that map in `data`.

### SUCCESS / close response

To end the flow, return the reserved `SUCCESS` screen. The only required payload is `flow_token` under `extension_message_response.params`; add any params you want echoed to the completion webhook:

```json
{
  "version": "3.0",
  "screen": "SUCCESS",
  "data": {
    "extension_message_response": {
      "params": {
        "flow_token": "THE_SAME_TOKEN",
        "summary": "Booked 2026-08-01 10:00"
      }
    }
  }
}
```

This closes the flow UI and delivers a completion webhook (`nfm_reply`) with those params to your messages webhook, where you finalize the transaction.

### Health check and error ack

```json
// ping  ->
{ "data": { "status": "active" } }

// client error notification ->
{ "data": { "acknowledged": true } }
```

## Publishing gates

An endpoint flow won't publish until Meta's `ping` health check succeeds and your encryption public key is uploaded/valid. Once **published, Flow JSON is immutable** — change it by creating a new version.

> Note: the exact `INIT`/`ping`/error-notification request bodies and the encryption handshake should be confirmed against Meta's live "Implementing your Flow Endpoint" guide when building a real server — the response contract above is the part you encode in Flow JSON and generate against.
