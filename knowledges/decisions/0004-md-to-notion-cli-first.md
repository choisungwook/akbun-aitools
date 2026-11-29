---
type: Architecture Decision Record
title: "0004 Notion sync prefers CLI, MCP as fallback"
description: "Use the Notion CLI first; MCP only for what the CLI cannot do"
tags: [decision]
generated: { by: claude-code/claude-opus-5-5, at: 2026-11-29T18:00:00Z }
---

# Notion Sync Prefers CLI With MCP Fallback

Scope: akbun-writing / akbun-md-to-notion

## Decision

Use the Notion CLI first and MCP only when the CLI cannot perform the required operation. Detect changes with a payload hash; an automation may update the same previously approved Notion page without asking again.

## Reason

CLI execution is reproducible and retryable. MCP remains necessary for operations that the CLI cannot express without making it the default path.

