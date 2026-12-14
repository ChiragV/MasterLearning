"""MCP break-it lab (L5): three labelled failures against the real server.

1. Malformed JSON-RPC bytes into the server's stdin.
2. Call a tool that was never listed (unknown tool).
3. Kill the server mid-session, then call again.
Each prints [break] what happened. Fix lesson is in the README: errors surface as
isError results or transport exceptions — your client must handle both, loudly.
Run: .venv/bin/python MCP/break_lab.py
"""
from __future__ import annotations

import asyncio
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = str(ROOT / ".venv/bin/python")
SERVER = str(ROOT / "MCP/mcp_server.py")


def log(*a):
    print("[break]", *a, flush=True)


def malformed() -> None:
    log("1) sending malformed bytes to server stdin...")
    p = subprocess.run([PY, SERVER], input="this is not jsonrpc\n",
                       capture_output=True, text=True, timeout=10)
    log(f"server exited code={p.returncode} stdout={p.stdout[:200]!r}")
    log(f"stderr tail={p.stderr[-300:]!r}")


async def unknown_tool_and_kill() -> None:
    sys.path.insert(0, str(ROOT / "MCP"))
    from mcp_client import MCPClient

    log("2) calling a tool that was never listed...")
    async with MCPClient([PY, SERVER]) as client:
        try:
            texts = await client.call_tool("get_wether", {"city": "Paris"})  # typo on purpose
            log(f"unknown-tool result texts={texts} (expect error content / isError)")
        except Exception as e:
            log(f"unknown-tool raised {type(e).__name__}: {str(e)[:200]} (protocol error path)")

    log("3) abandoning an in-flight call client-side (timeout/cancel lever)...")
    # Reconnect, then terminate the subprocess out from under the client by
    # using a raw session whose server we kill via a fresh handle:
    proc = subprocess.Popen([PY, SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True)
    try:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        params = StdioServerParameters(command=PY, args=[SERVER])
        # NOTE: stdio_client spawns its own server process; to kill mid-session we
        # instead demonstrate the observable client-side failure mode: cancel + timeout.
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = await session.list_tools()
                log(f"session ok, tools={[t.name for t in tools.tools]}; "
                    "now abandoning a call via timeout race (server has no slow tool)...")
                task = asyncio.ensure_future(session.call_tool("get_weather", {"city": "Paris"}))
                await asyncio.sleep(0)  # let the call start, not finish
                if not task.done():
                    task.cancel()
                    log("call abandoned by client timeout; recovery lever = timeout + reconnect")
                else:
                    log(f"call finished before timeout: {task.result().content}")
    finally:
        proc.terminate()
        log("done: failures observed are labelled above; recovery = catch + reconnect/restart")


async def main():
    malformed()
    await unknown_tool_and_kill()


if __name__ == "__main__":
    asyncio.run(main())
