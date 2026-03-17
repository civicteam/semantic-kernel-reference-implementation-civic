import os
import asyncio
from dotenv import load_dotenv
from semantic_kernel import Kernel
from semantic_kernel.connectors.mcp import MCPStreamableHttpPlugin
from semantic_kernel.connectors.ai.anthropic import AnthropicChatCompletion

load_dotenv()

async def main():
    kernel = Kernel()
    kernel.add_service(AnthropicChatCompletion(
        ai_model_id="claude-sonnet-4-6",
        api_key=os.environ["ANTHROPIC_API_KEY"],
    ))

    async with MCPStreamableHttpPlugin(
        name="civic",
        url=os.environ.get("CIVIC_URL", "https://nexus.civic.com/hub/mcp"),
        headers={"Authorization": f"Bearer {os.environ['CIVIC_TOKEN']}"},
    ) as civic_plugin:
        kernel.add_plugin(civic_plugin)
        plugin = kernel.plugins.get("civic")
        print(f"Loaded {len(plugin.functions)} functions from Civic")

        result = await kernel.invoke_prompt(
            "What tool categories do you have access to? Be brief. Do not call any tools."
        )
        print(result)

if __name__ == "__main__":
    asyncio.run(main())
