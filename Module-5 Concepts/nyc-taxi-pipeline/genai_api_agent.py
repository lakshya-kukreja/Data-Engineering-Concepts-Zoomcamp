import os
import asyncio
from dotenv import load_dotenv
import google.generativeai as genai
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("\n❌ ERROR: Python cannot find your API key! Check your .env file.")
    exit(1)


genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

async def run_ai_agent():
    print("Initializing an LLM connecting to the DuckDB Server...")
    server_params = StdioServerParameters(
        command="uv",
        args=['run', 'taxi_server.py']
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            question = input("\nAsk a question about the total revenue of a specific day: ")
            
            prompt = f"""
            You are a data-engineering AI assistant. A user has asked you: "{question}". You don't know the 
            answer but you have access to a database tool called 'get_daily_revenue'. To use it, you must 
            reply in EXACTLY this format: TOOL_CALL: get_daily_revenue | YYYY-MM-DD
            """
            
            response = model.generate_content(prompt)
            print(f"\n[Gemini's thought process]: {response.text.strip()}")
            
            if "TOOL_CALL:" in response.text:
                parts = response.text.split("|")
                tool_name = parts[0].replace("TOOL_CALL:", "").strip()
                target_date = parts[1].strip()
                
                print(f"\n[System]: Executing {tool_name} for {target_date} via MCP...")
                
                result = await session.call_tool(tool_name, arguments={"trip_date": target_date})
                db_data = result.content[0].text
                print(f"[System]: DuckDB successfully returned: '{db_data}'")
                
                final_prompt = f"The database returned this raw data: {db_data}. Answer the user's original question naturally."
                final_response = model.generate_content(final_prompt)
                
                print(f"\n[Gemini's final answer]: {final_response.text.strip()}\n")

if __name__ == "__main__":
    asyncio.run(run_ai_agent())