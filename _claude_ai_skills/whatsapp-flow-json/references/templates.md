# Templates

Copy-ready Flow JSON for the common shapes. Adapt one of these rather than starting from a blank file. All use `version` 7.3 — change it to the target version, and drop any feature the target doesn't support.

## 1. Single-screen static form (Form + complete)

No endpoint. One terminal screen; the Footer `complete`s and submits `${form.*}` to your webhook.

```json
{
  "version": "7.3",
  "screens": [
    {
      "id": "CONTACT",
      "title": "Contact us",
      "terminal": true,
      "success": true,
      "data": {},
      "layout": {
        "type": "SingleColumnLayout",
        "children": [
          { "type": "TextHeading", "text": "Send us a message" },
          {
            "type": "Form",
            "name": "contact_form",
            "children": [
              { "type": "TextInput", "name": "full_name", "label": "Your name", "input-type": "text", "required": true },
              { "type": "TextInput", "name": "email", "label": "Email", "input-type": "email", "required": true },
              { "type": "TextArea", "name": "message", "label": "Message", "required": true },
              {
                "type": "Footer",
                "label": "Submit",
                "on-click-action": {
                  "name": "complete",
                  "payload": { "full_name": "${form.full_name}", "email": "${form.email}", "message": "${form.message}" }
                }
              }
            ]
          }
        ]
      }
    }
  ]
}
```

## 2. Two-screen static flow (navigate + carry payload)

Screen 1 collects input and `navigate`s to screen 2, passing a payload that becomes screen 2's `${data.*}`. Screen 2 is terminal and `complete`s. Note every payload key is declared in the target's `data`.

```json
{
  "version": "7.3",
  "screens": [
    {
      "id": "DETAILS",
      "title": "Your details",
      "data": {},
      "layout": {
        "type": "SingleColumnLayout",
        "children": [
          {
            "type": "Form",
            "name": "details_form",
            "children": [
              { "type": "TextInput", "name": "name", "label": "Full name", "input-type": "text", "required": true },
              {
                "type": "Dropdown", "name": "topic", "label": "Topic", "required": true,
                "data-source": [ { "id": "sales", "title": "Sales" }, { "id": "support", "title": "Support" } ]
              },
              {
                "type": "Footer",
                "label": "Continue",
                "on-click-action": {
                  "name": "navigate",
                  "next": { "type": "screen", "name": "REVIEW" },
                  "payload": { "name": "${form.name}", "topic": "${form.topic}" }
                }
              }
            ]
          }
        ]
      }
    },
    {
      "id": "REVIEW",
      "title": "Review",
      "terminal": true,
      "success": true,
      "data": {
        "name": { "type": "string", "__example__": "Ada Lovelace" },
        "topic": { "type": "string", "__example__": "support" }
      },
      "layout": {
        "type": "SingleColumnLayout",
        "children": [
          { "type": "TextHeading", "text": "Please confirm" },
          { "type": "TextBody", "text": "Name: ${data.name}" },
          { "type": "TextBody", "text": "Topic: ${data.topic}" },
          {
            "type": "Footer",
            "label": "Confirm",
            "on-click-action": { "name": "complete", "payload": { "name": "${data.name}", "topic": "${data.topic}" } }
          }
        ]
      }
    }
  ]
}
```

## 3. Dynamic endpoint flow (DatePicker → data_exchange → slots → SUCCESS)

Endpoint-powered: `data_api_version` set, `routing_model` present. Picking a date fires `data_exchange`; the server returns the slots screen populated with fetched data; confirming a slot fires another `data_exchange` that returns `SUCCESS`. The matching server request/response are in `endpoint.md`.

```json
{
  "version": "7.3",
  "data_api_version": "3.0",
  "routing_model": { "APPOINTMENT_DATE": ["APPOINTMENT_SLOTS"], "APPOINTMENT_SLOTS": [] },
  "screens": [
    {
      "id": "APPOINTMENT_DATE",
      "title": "Book appointment",
      "data": {},
      "layout": {
        "type": "SingleColumnLayout",
        "children": [
          {
            "type": "Form",
            "name": "date_form",
            "children": [
              { "type": "DatePicker", "name": "appointment_date", "label": "Choose a date", "required": true },
              {
                "type": "Footer",
                "label": "See times",
                "on-click-action": { "name": "data_exchange", "payload": { "appointment_date": "${form.appointment_date}" } }
              }
            ]
          }
        ]
      }
    },
    {
      "id": "APPOINTMENT_SLOTS",
      "title": "Available times",
      "terminal": true,
      "success": true,
      "data": {
        "slots": {
          "type": "array",
          "items": { "type": "object", "properties": { "id": { "type": "string" }, "title": { "type": "string" } } },
          "__example__": [ { "id": "slot-1", "title": "10:00" }, { "id": "slot-2", "title": "11:30" } ]
        }
      },
      "layout": {
        "type": "SingleColumnLayout",
        "children": [
          {
            "type": "Form",
            "name": "slot_form",
            "children": [
              { "type": "RadioButtonsGroup", "name": "slot", "label": "Pick a time", "required": true, "data-source": "${data.slots}" },
              {
                "type": "Footer",
                "label": "Confirm booking",
                "on-click-action": { "name": "data_exchange", "payload": { "slot": "${form.slot}" } }
              }
            ]
          }
        ]
      }
    }
  ]
}
```
