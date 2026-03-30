import asyncio
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession

async def run_custom_client():
    print("Starting AI Connection...")
    
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "taxi_server.py"]
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            
            await session.initialize()
            
            tools_response = await session.list_tools()
            tool_names = [t.name for t in tools_response.tools]
            print(f"\nSuccess! We finally reached to the tool names : {tool_names}")
            
            result = await session.call_tool(
                "get_daily_revenue", arguments={"trip_date": "2024-01-15"}
            )
            
            print(f"\n[Server Response]: {result.content[0].text}")
    
    
if __name__ == "__main__":
    asyncio.run(run_custom_client())