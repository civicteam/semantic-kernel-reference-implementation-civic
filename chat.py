import os
import asyncio
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from semantic_kernel import Kernel
from semantic_kernel.connectors.mcp import MCPStreamableHttpPlugin
from semantic_kernel.connectors.ai.anthropic import AnthropicChatCompletion

load_dotenv()

CIVIC_URL = os.environ.get("CIVIC_URL", "https://nexus.civic.com/hub/mcp")
CIVIC_TOKEN = os.environ["CIVIC_TOKEN"]

kernel = None
civic_plugin_ctx = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global kernel, civic_plugin_ctx
    kernel = Kernel()
    kernel.add_service(AnthropicChatCompletion(
        ai_model_id="claude-sonnet-4-6",
        api_key=os.environ["ANTHROPIC_API_KEY"],
    ))
    civic_plugin_ctx = MCPStreamableHttpPlugin(
        name="civic",
        url=CIVIC_URL,
        headers={"Authorization": f"Bearer {CIVIC_TOKEN}"},
    )
    await civic_plugin_ctx.__aenter__()
    kernel.add_plugin(civic_plugin_ctx)
    plugin = kernel.plugins.get("civic")
    print(f"Loaded {len(plugin.functions)} functions from Civic")
    yield
    await civic_plugin_ctx.__aexit__(None, None, None)

app = FastAPI(lifespan=lifespan)

HTML = """<!DOCTYPE html><html><head><title>Semantic Kernel + Civic</title><style>body{font-family:system-ui;max-width:800px;margin:40px auto;padding:0 20px;background:#f5f5f5}#chat{background:white;border-radius:8px;padding:20px;min-height:400px;margin-bottom:16px;overflow-y:auto}.msg{margin:8px 0;padding:8px 12px;border-radius:6px}.user{background:#e3f2fd;text-align:right}.assistant{background:#f3e5f5}#input-row{display:flex;gap:8px}#input{flex:1;padding:10px;border:1px solid #ddd;border-radius:6px;font-size:14px}button{padding:10px 20px;background:#6366f1;color:white;border:none;border-radius:6px;cursor:pointer}</style></head><body><h2>Semantic Kernel + Civic MCP Hub</h2><div id="chat"></div><div id="input-row"><input id="input" placeholder="Ask something..." onkeydown="if(event.key==='Enter')send()"><button onclick="send()">Send</button></div><script>async function send(){const i=document.getElementById('input'),c=document.getElementById('chat'),m=i.value.trim();if(!m)return;i.value='';c.innerHTML+=`<div class="msg user">${m}</div>`;const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:m})});const d=await r.json();c.innerHTML+=`<div class="msg assistant">${d.response}</div>`;c.scrollTop=c.scrollHeight;}</script></body></html>"""

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(req: ChatRequest):
    result = await kernel.invoke_prompt(req.message)
    return {"response": str(result)}

@app.get("/")
async def root():
    return HTMLResponse(HTML)
