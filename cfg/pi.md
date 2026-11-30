# Pi

## Install Pi

```
curl -fsSL https://pi.dev/install.sh | sh

powershell -c "irm https://pi.dev/install.ps1 | iex"
```

## Install extensions

Enabled:

```
pi install npm:@narumitw/pi-usage
pi install npm:pi-tidy
pi install npm:@jack-yang/pi-tps-meter
pi install npm:pi-context-view
pi install npm:@ssk_dev/pi-web-access-lean
pi install npm:@ssk_dev/pi-docs-slim
```

Disabled:

```
pi install npm:pi-goal-x
pi install npm:@ssk_dev/pi-subagents-lean
pi install npm:@ssk_dev/rpiv-ask-user-question-lean
```

## Setup Engineering Constitutions

```sh
git clone https://github.com/karin0/constitutions ~/.constitutions
ln -s ~/.constitutions/CONSTITUTIONS.md ~/.pi/agent/AGENTS.md
ln -s ~/.constitutions/WRITING.md ~/.pi/agent/WRITING.md
```

## Setup ~/.pi/agent/settings.json

Append:

```json
{
  "packages": [
    {
      "source": "npm:pi-goal-x",
      "extensions": [
        "-extensions\\goal.ts"
      ]
    },
    "npm:@narumitw/pi-usage",
    {
      "source": "npm:pi-tidy",
      "extensions": [
        "+src\\index.ts"
      ]
    },
    {
      "source": "npm:@mobrienv/pi-tidy-tools",
      "extensions": [
        "-index.ts"
      ]
    },
    {
      "source": "npm:pi-subagents-lite",
      "extensions": [
        "-src\\index.ts"
      ]
    },
    "npm:@jack-yang/pi-tps-meter",
    "npm:pi-context-view",
    {
      "source": "npm:@ssk_dev/pi-subagents-lean",
      "extensions": [
        "-index.ts"
      ]
    },
    {
      "source": "npm:@ssk_dev/pi-web-access-lean",
      "extensions": [
        "+index.ts"
      ]
    },
    {
      "source": "npm:@ssk_dev/rpiv-ask-user-question-lean",
      "extensions": [
        "-index.ts"
      ]
    },
    {
      "source": "npm:@ssk_dev/pi-docs-slim",
      "extensions": [
        "+extensions\\remove-pi-docs.ts"
      ]
    }
  ],
  "defaultTools": [
    "+codemode",
    "-tool_search"
  ],
  "extensions": [
    "-builtin:mcp",
    "-builtin:tool-search"
  ],
  "tidy": {
    "groupOpen": true,
    "alwaysShowTools": []
  },
  "compaction": {
    "keepRecentTokens": 1000
  }
}
```

## Setup ~/.pi/agent/models.json

https://github.com/soster/qwen38-thinking-levels

```json
{
  "providers": {
    "llama.cpp": {
      "modelOverrides": {
        "<model_name>": {
          "reasoning": true,
          "thinkingLevelMap": {
            "off": "off", "minimal": null, "low": "low",
            "medium": "medium", "high": "high", "xhigh": null, "max": "max"
          },
          "compat": {
            "thinkingFormat": "chat-template",
            "chatTemplateKwargs": {
              "enable_thinking": { "$var": "thinking.enabled" },
              "reasoning_effort": { "$var": "thinking.effort", "omitWhenOff": true }
            }
          }
        }
      }
    }
  }
}
```

## (Optional) Setup ~/.pi/agent/pi-tps-meter/config.json

```json
{
    "spinner.enabled": true
}
```
