# Arabic MCP Server

Model Context Protocol server for Arabic text processing. Gives any MCP-compatible AI agent (Hermes, Claude Code, etc.) Arabic text capabilities.

## Tools

| Tool | Description |
|------|-------------|
| `normalize_arabic` | Remove diacritics, normalize alef/taa variants, clean tatweel |
| `detect_injection` | Detect Arabic prompt injection patterns (role override, jailbreak, encoding bypass) |
| `estimate_tokens` | Estimate token count for Arabic text (accounts for 2-3x token density) |
| `clean_arabic_text` | Clean, extract, truncate, split Arabic text |

## Installation

```bash
pip install arabic-mcp-server
```

## Usage

### With Hermes Agent

Add to your `~/.hermes/config.yaml`:

```yaml
mcp_servers:
  arabic:
    command: arabic-mcp-server
    args: []
```

### With Claude Code

```bash
# Add MCP server
claude mcp add arabic -- arabic-mcp-server
```

### Standalone

```bash
arabic-mcp-server
```

## Tools Reference

### normalize_arabic

```
Parameters:
  text (str): Arabic text to normalize
  remove_diacritics (bool, default=True): Remove tashkeel marks
  normalize_alef (bool, default=True): أ إ آ → ا
  normalize_taa (bool, default=False): ة → ه (may change meaning)
  remove_tatweel (bool, default=True): Remove kashida
```

### detect_injection

```
Parameters:
  text (str): Text to scan for injection attempts
  language (str, default="auto"): "arabic", "english", "mixed", "auto"
  strict (bool, default=False): Lower confidence threshold for flagging

Returns:
  is_injection (bool)
  severity (str): "low", "medium", "high", "critical"
  confidence (float): 0.0-1.0
  patterns_matched (list)
  details (str)
```

### estimate_tokens

```
Parameters:
  text (str): Text to estimate
  model (str, default="gpt-4"): Model name (gpt-4, claude-3-opus, llama-3, etc.)

Returns:
  estimated_tokens (int)
  text_length (int)
  language_ratio (float)
  tokens_per_char (float)
  estimated_cost_usd (float)
```

### clean_arabic_text

```
Parameters:
  text (str): Arabic text to process
  operation (str): "clean", "extract", "truncate", "sentences"
  max_chars (int, default=500): For truncate operation
```

## Arabic Coverage

Zero Arabic MCP servers exist on GitHub. This is the first.

Built by [RESISTENZA](https://github.com/ResistenzaAI).
