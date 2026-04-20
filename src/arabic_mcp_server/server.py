"""Main MCP server for Arabic text processing."""

import json
import asyncio
import logging

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .tools.normalize import normalize_arabic, arabic_ratio
from .tools.injection import detect_injection
from .tools.tokens import estimate_tokens
from .tools.clean import clean_arabic_text, extract_arabic, truncate_arabic, split_sentences

logger = logging.getLogger(__name__)

server = Server("arabic-mcp-server")


TOOLS = [
    Tool(
        name="normalize_arabic",
        description="Normalize Arabic text — remove diacritics (tashkeel), normalize alef variants (أ إ آ → ا), "
                    "normalize taa marbuta (ة → ه), remove tatweel (kashida). Returns normalized text.",
        inputSchema={
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Arabic text to normalize"},
                "remove_diacritics": {"type": "boolean", "default": True, "description": "Remove tashkeel marks"},
                "normalize_alef": {"type": "boolean", "default": True, "description": "Normalize أ إ آ → ا"},
                "normalize_taa": {"type": "boolean", "default": False, "description": "Normalize ة → ه (may change meaning)"},
                "remove_tatweel": {"type": "boolean", "default": True, "description": "Remove kashida (ـ)"},
            },
            "required": ["text"],
        },
    ),
    Tool(
        name="detect_injection",
        description="Detect Arabic prompt injection attempts — role override, system prompt extraction, "
                    "jailbreak patterns, encoding bypasses (zero-width chars, RTL override). "
                    "Also detects English injection patterns in mixed Arabic-English text.",
        inputSchema={
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to scan for injection attempts"},
                "language": {"type": "string", "enum": ["arabic", "english", "mixed", "auto"], "default": "auto",
                             "description": "Language hint for detection"},
                "strict": {"type": "boolean", "default": False, "description": "Lower confidence threshold for flagging"},
            },
            "required": ["text"],
        },
    ),
    Tool(
        name="estimate_tokens",
        description="Estimate token count for Arabic text. Accounts for Arabic's 2-3x higher token density "
                    "compared to English. Supports GPT-4, Claude, Llama, Gemini, Mistral models. "
                    "Returns estimated tokens, cost, and language ratio.",
        inputSchema={
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to estimate token count for"},
                "model": {"type": "string", "default": "gpt-4",
                          "description": "Model name (gpt-4, gpt-4o, claude-3-opus, llama-3, gemini, etc.)"},
            },
            "required": ["text"],
        },
    ),
    Tool(
        name="clean_arabic_text",
        description="Process Arabic text — clean (remove tatweel, normalize whitespace), "
                    "extract Arabic from mixed content, truncate at word boundary, or split into sentences.",
        inputSchema={
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Arabic text to process"},
                "operation": {"type": "string", "enum": ["clean", "extract", "truncate", "sentences"],
                              "default": "clean", "description": "Operation to perform"},
                "max_chars": {"type": "integer", "default": 500, "description": "Max characters for truncate operation"},
            },
            "required": ["text"],
        },
    ),
]


@server.list_tools()
async def list_tools():
    return TOOLS


@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "normalize_arabic":
        result = normalize_arabic(
            text=arguments["text"],
            remove_diacritics=arguments.get("remove_diacritics", True),
            normalize_alef=arguments.get("normalize_alef", True),
            normalize_taa=arguments.get("normalize_taa", False),
            remove_tatweel=arguments.get("remove_tatweel", True),
        )
        ratio = arabic_ratio(result)
        return [TextContent(type="text", text=json.dumps({
            "normalized": result,
            "arabic_ratio": round(ratio, 2),
        }, ensure_ascii=False))]

    elif name == "detect_injection":
        result = detect_injection(
            text=arguments["text"],
            language=arguments.get("language", "auto"),
            strict=arguments.get("strict", False),
        )
        return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]

    elif name == "estimate_tokens":
        result = estimate_tokens(
            text=arguments["text"],
            model=arguments.get("model", "gpt-4"),
        )
        return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]

    elif name == "clean_arabic_text":
        text = arguments["text"]
        operation = arguments.get("operation", "clean")
        max_chars = arguments.get("max_chars", 500)

        if operation == "clean":
            result_text = clean_arabic_text(text)
        elif operation == "extract":
            result_text = extract_arabic(text)
        elif operation == "truncate":
            result_text = truncate_arabic(text, max_chars)
        elif operation == "sentences":
            sentences = split_sentences(text)
            return [TextContent(type="text", text=json.dumps({"sentences": sentences, "count": len(sentences)}, ensure_ascii=False))]
        else:
            result_text = clean_arabic_text(text)

        return [TextContent(type="text", text=json.dumps({"result": result_text}, ensure_ascii=False))]

    else:
        raise ValueError(f"Unknown tool: {name}")


def main():
    """Run the MCP server over stdio."""
    logging.basicConfig(level=logging.INFO)
    asyncio.run(stdio_server(server).run())


if __name__ == "__main__":
    main()
