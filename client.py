import asyncio
import requests
from mcp import ClientSession, types
from mcp.client.streamable_http import streamablehttp_client
from contextlib import AsyncExitStack

# url = "http://127.0.0.1:8000/mcp/"

# headers = {
#     "Accept":"application/json, text/event-stream"
# }

# body={
#     "jsonrpc":"2.0",
#       "method": "tools/list",
#       "id":1,
#       "params": {}
#       }

# response = requests.post(url, headers=headers, json=body)

# for line in response.iter_lines():
#     if line:
#         print(line)

class MCPClient:
    def __init__(self, url):
        self.url = url
        self.stack = AsyncExitStack() 
        self._sess = None   #This will keep track of the session that we will create with the server 

    async def list_tools(self):
        async with self.session as session:
            response = (await session.list_tools()).tools
            return response
        
    async def __aenter__(self):
        read, write, _ = await self.stack.enter_async_context(
            streamablehttp_client(self.url)
        )   # This function is making the connection with the server
            # This function manages the connection with the mcp server

        self._sess = await self.stack.enter_async_context(
            ClientSession(read, write) 
            # Here we are utilizing the read and write functions coming from the server
        )   
    # Here ClientSession is the session provided by the mcp library so we are using the method
    # So that's why we are calling the list_tools method from the mcp library.
    # We are making the session with the jsonrpc connection
    # This function manages the session with the mcp server
        await self._sess.initialize()
        return self
    
    async def __aexit__(self, *args):
       await self.stack.aclose()
    
    async def list_tools(self) -> list[types.Tool]:
        return (await self._sess.list_tools()).tools
    
    async def call_tool(self, tool_name, *args, **kwargs):
        return await self._sess.call_tool(tool_name, *args, **kwargs)
    
    async def resources(self):
        return await self._sess.resources()

async def main():
    async with MCPClient("http://127.0.0.1:8000/mcp/") as client:
        tools = await client.list_tools()
        # print(tools, " tools")
        for tool in tools:
            print(tool)

async def add_tool_call():
    async with MCPClient("http://127.0.0.1:8000/mcp/") as client:
        result = await client.call_tool("add_nums", {"num1": 5, "num2": 10})
        # print(tools, " tools")
        print(result)

asyncio.run(main())
# asyncio.run(add_tool_call())