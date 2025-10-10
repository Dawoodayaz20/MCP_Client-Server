import asyncio
import requests
from pydantic import AnyUrl
from mcp import ClientSession, types
from mcp.client.streamable_http import streamablehttp_client
from contextlib import AsyncExitStack
import json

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
    
    async def list_resources(self) -> list[types.Resource]:
        assert self._sess, "Session not available."
        result : types.ListResourcesResult = await self._sess.list_resources()
        return result.resources
    
    async def read_resources(self, uri:str)-> types.ReadResourceResult:
        assert self._sess, "Session not available."
        _url = AnyUrl(uri)
        result = await self._sess.read_resource(_url)
        resource = result.contents[0]
        if isinstance(resource, types.TextResourceContents):
            if resource.mimeType == "application/json":     # This mimeType is coming from ReadResourceResult class. 
                try:
                    return json.loads(resource.text)
                except json.JSONDecodeError as e:
                    print(f"Error decoding JSON: {e}")
        return resource

async def main():
    async with MCPClient("http://127.0.0.1:8000/mcp/") as client:
        tools = await client.list_tools()
        print(tools, " tools")
        for tool in tools:
            print(tool)

async def add_tool_call():
    async with MCPClient("http://127.0.0.1:8000/mcp/") as client:
        result = await client.call_tool("add_nums", {"num1": 5, "num2": 10})
        print(result)

async def list_resource():
    async with MCPClient("http://127.0.0.1:8000/mcp/") as client:
        list = await client.list_resources()
        for resource in list:
            print(f"List of resources are \n{resource}")

async def check_resources():
    async with MCPClient("http://127.0.0.1:8000/mcp/") as client:
        resources = await client.read_resources("docs://documents")
        # print(resources, " tools")
        for resource in resources:
            print("READ RESOURCES", resource)

# asyncio.run(main())
# asyncio.run(add_tool_call())
# asyncio.run(check_resources())
asyncio.run(list_resource())