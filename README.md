# Semantic Kernel + Civic MCP Hub

Connect [Semantic Kernel](https://github.com/microsoft/semantic-kernel) agents to [Civic's MCP Hub](https://docs.civic.com/civic/recipes/semantic-kernel) — giving your agents access to 85 MCP servers with built-in security, auditability, and access control.

## Prerequisites

- Python 3.10+
- A Civic account and token — get one at [nexus.civic.com](https://nexus.civic.com)
- An Anthropic API key

## Important: Pydantic Compatibility Warning

> **Semantic Kernel conflicts with Pydantic v4.** The `pyproject.toml` pins `pydantic>=2.0.0,<3.0.0`. If you have other projects requiring Pydantic v4+, use a separate virtual environment for this project.

Semantic Kernel is also undergoing a merger with AutoGen. The `MCPStreamableHttpPlugin` API used here reflects `semantic-kernel>=1.30.0`. Check the [SK changelog](https://github.com/microsoft/semantic-kernel/releases) if you encounter import errors.

## Setup

```bash
# Clone and enter the repo
git clone https://github.com/titus-civic/semantic-kernel-reference-implementation-civic
cd semantic-kernel-reference-implementation-civic

# Create a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .

# Copy and fill in env vars
cp .env.example .env
```

Edit `.env`:

```
CIVIC_TOKEN=your_civic_token_here
CIVIC_URL=https://nexus.civic.com/hub/mcp
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

## Usage

### Run the basic agent

```bash
python main.py
```

This connects to Civic's MCP Hub, lists the loaded tools, and asks a single question.

### Run the chat server

```bash
uvicorn chat:app --reload
```

Then open [http://localhost:8000](http://localhost:8000) in your browser for an interactive chat UI.

## Key Implementation Notes

- `MCPStreamableHttpPlugin` requires `name` as the first positional argument.
- The plugin is used as an async context manager (`async with`). In the FastAPI server, `__aenter__`/`__aexit__` are called manually during lifespan to keep the connection alive.
- Use `kernel.invoke_prompt()` for simple prompt-based invocations.
- The Anthropic integration is via `AnthropicChatCompletion` from `semantic_kernel.connectors.ai.anthropic`.

## Learn More

Full integration guide: [https://docs.civic.com/civic/recipes/semantic-kernel](https://docs.civic.com/civic/recipes/semantic-kernel)
