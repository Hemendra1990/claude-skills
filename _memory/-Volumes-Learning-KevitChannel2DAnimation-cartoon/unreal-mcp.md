---
name: unreal-mcp
description: "Unreal Engine 5.8 MCP set up 2026-11-30 — Epic's built-in plugin, HTTP 127.0.0.1:8000/mcp, registered as user-scope \"unreal\""
metadata:
  node_type: memory
  type: reference
  originSessionId: 9967fe59-eb82-4e72-9de7-f9e65c8c9361
  modified: 2026-11-30T07:33:35.285Z
---

Unreal MCP = Epic's own experimental plugin in UE 5.8 (`Engine/Plugins/Experimental/ModelContextProtocol`), not a third-party repo. No Python bridge needed.

- Project: `~/Documents/Unreal Projects/UnrealMCPProject` (plugins ModelContextProtocol + AllToolsets + PythonScriptPlugin + ModelingToolsEditorMode).
- Server settings in project `Config/DefaultEditorPerProjectUserSettings.ini`: bAutoStartServer=True, port 8000, path /mcp. Other projects need the plugin enabled + same settings (or launch flag `-ModelContextProtocolStartServer`).
- Claude Code: `claude mcp add --transport http --scope user unreal http://127.0.0.1:8000/mcp` (done). Connects only while the editor is open.
- Tool-search mode exposes 3 meta tools: list_toolsets, describe_toolset, call_tool. Toolsets include Editor app/logs, Fab search+install, DataRegistry, semantic search, agent skills.
- Port 8000 clashes with common dev servers (python -m http.server); change ServerPortNumber + re-add MCP if so.
