"""
Multi-agent system with Google ADK featuring:
- Main agent with GitHub and Grafana MCP tools
- Parallel summarizer agent for Grafana queries
Uses create_session to properly initialize sessions before running.
"""
import os
import sys
import asyncio
import uuid
from pathlib import Path
# from dotenv import load_dotenv

# load_dotenv()

# Load environment variables
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass

# Check for required API key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    print("❌ CRITICAL: GOOGLE_API_KEY is not set.")
    sys.exit(1)
print("✅ GOOGLE_API_KEY loaded.")

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
if GITHUB_TOKEN:
    print("✅ GITHUB_TOKEN loaded.")
else:
    print("⚠️ GITHUB_TOKEN not set.")

# Check for Grafana configuration
GRAFANA_URL = os.getenv("GRAFANA_URL", "http://localhost:3000")
GRAFANA_SERVICE_ACCOUNT_TOKEN = os.getenv("GRAFANA_SERVICE_ACCOUNT_TOKEN")
if GRAFANA_SERVICE_ACCOUNT_TOKEN:
    print("✅ GRAFANA_SERVICE_ACCOUNT_TOKEN loaded.")
else:
    print("⚠️ GRAFANA_SERVICE_ACCOUNT_TOKEN not set. Grafana MCP may not work.")

# Import required modules
from google.genai import types
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StreamableHTTPServerParams,
    StdioConnectionParams,
)
from google.adk.runners import InMemoryRunner
from mcp import StdioServerParameters

print("✅ ADK components imported.")

# Helper to create message objects
def create_message(text):
    """Wrap text in proper message format."""
    return types.Content(
        role="user",
        parts=[types.Part(text=text)]
    )

# Helper to check if query is about Grafana
def is_grafana_query(query: str) -> bool:
    """Check if the query is related to Grafana."""
    grafana_keywords = [
        "grafana", "dashboard", "panel", "datasource", 
        "prometheus", "loki", "alert", "monitoring",
        "metrics", "logs", "visualization"
    ]
    query_lower = query.lower()
    return any(keyword in query_lower for keyword in grafana_keywords)

# Create GitHub MCP toolset
mcp_github = McpToolset(
    connection_params=StreamableHTTPServerParams(
        url="https://api.githubcopilot.com/mcp/",
        headers={
            **({"Authorization": f"Bearer {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}),
            "X-MCP-Toolsets": "all",
            "X-MCP-Readonly": "true"
        },
    )
)
print("✅ GitHub MCP tool created.")

# Create Grafana MCP toolset (stdio mode with binary)
mcp_grafana = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="mcp-grafana",  # Make sure this binary is in your PATH or use full path
            args=[],  # Add args like ["-debug"] if you want detailed logging
            env={
                "GRAFANA_URL": GRAFANA_URL,
                "GRAFANA_SERVICE_ACCOUNT_TOKEN": GRAFANA_SERVICE_ACCOUNT_TOKEN or "",
            },
        ),
        timeout=10.0,  # Increase timeout if needed
    )
)
print("✅ Grafana MCP tool created.")

# Create main agent with both MCP toolsets
main_agent = LlmAgent(
    model=Gemini(model="gemini-2.5-flash-lite"),
    name="main_agent",
    instruction="Help users get information from GitHub and Grafana. Provide detailed and accurate responses. Be concise and helpful.",
    tools=[
        mcp_github,
        mcp_grafana,
    ],
)
print("✅ Main agent created.")

# Create summarizer agent (no tools, just summarization)
summarizer_agent = LlmAgent(
    model=Gemini(model="gemini-2.5-flash-lite"),
    name="summarizer_agent",
    instruction="""You are a summarization expert. Your job is to:
    1. Read the detailed response about Grafana
    2. Create a concise, bullet-point summary highlighting the key points
    3. Keep it under 5 bullet points
    4. Focus on actionable information and important details
    Format your response as:
    📝 **Summary:**
    • [key point 1]
    • [key point 2]
    • [key point 3]
    """,
    tools=[],  # No tools needed for summarization
)
print("✅ Summarizer agent created.")

# Create runners
main_runner = InMemoryRunner(agent=main_agent, app_name="agents")
summarizer_runner = InMemoryRunner(agent=summarizer_agent, app_name="agents")
print("✅ Runners created.")

# Helper to extract text from response
def extract_response_text(response) -> str:
    """Extract text content from agent response."""
    if not response:
        return ""
    
    text_parts = []
    if hasattr(response, 'content') and response.content and hasattr(response.content, 'parts'):
        for part in response.content.parts:
            if hasattr(part, 'text') and part.text:
                text_parts.append(part.text)
    elif hasattr(response, 'message') and response.message:
        text_parts.append(str(response.message))
    
    return "\n".join(text_parts)

# Parallel agent execution
async def run_agents_parallel(main_session_id: str, summarizer_session_id: str, 
                              user_id: str, user_input: str):
    """Run main agent and summarizer agent in parallel."""
    
    print("\n🤔 Main Agent: ", end="", flush=True)
    
    # Run main agent
    main_response = None
    async for event in main_runner.run_async(
        session_id=main_session_id,
        user_id=user_id,
        new_message=create_message(user_input)
    ):
        main_response = event
        print(".", end="", flush=True)
    
    print()  # newline
    
    # Extract main agent's response text
    main_text = extract_response_text(main_response)
    
    # Display main agent response
    if main_text:
        print(f"{main_text}\n")
    else:
        print("(no response)\n")
    
    # Run summarizer in parallel if we have a response
    if main_text and is_grafana_query(user_input):
        print("🔄 Generating summary...", end="", flush=True)
        
        # Create summarization prompt
        summary_prompt = f"Summarize the following Grafana-related response:\n\n{main_text}"
        
        summary_response = None
        async for event in summarizer_runner.run_async(
            session_id=summarizer_session_id,
            user_id=user_id,
            new_message=create_message(summary_prompt)
        ):
            summary_response = event
            print(".", end="", flush=True)
        
        print()  # newline
        
        # Display summary
        summary_text = extract_response_text(summary_response)
        if summary_text:
            print(f"\n{summary_text}\n")
    
    return main_response

# Interactive chat loop
async def main():
    """Runs the interactive chat loop with multi-agent support."""
    
    print("\n" + "="*60)
    print("🤖 Multi-Agent Chat (Main + Summarizer)")
    print("="*60)
    print("Type 'exit' or 'quit' to end the session.")
    print("Grafana queries will be automatically summarized!")
    print("="*60 + "\n")
    
    main_session_id = str(uuid.uuid4())
    summarizer_session_id = str(uuid.uuid4())
    user_id = "test_user"
    
    # CRITICAL: Create sessions for both agents
    print(f"🔄 Creating main agent session {main_session_id[:8]}...")
    await main_runner.session_service.create_session(
        session_id=main_session_id,
        user_id=user_id,
        app_name="agents"
    )
    print("✅ Main agent session created!")
    
    print(f"🔄 Creating summarizer agent session {summarizer_session_id[:8]}...")
    await summarizer_runner.session_service.create_session(
        session_id=summarizer_session_id,
        user_id=user_id,
        app_name="agents"
    )
    print("✅ Summarizer agent session created!\n")
    
    try:
        while True:
            try:
                user_input = input("You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Goodbye!")
                    break
                
                if not user_input:
                    continue
                
                # Check if this is a Grafana query
                if is_grafana_query(user_input):
                    print("🎯 Grafana query detected - will summarize response")
                
                # Run agents (main + optional summarizer in parallel)
                await run_agents_parallel(
                    main_session_id=main_session_id,
                    summarizer_session_id=summarizer_session_id,
                    user_id=user_id,
                    user_input=user_input
                )
                    
            except EOFError:
                print("\n👋 Exiting...")
                break
            except KeyboardInterrupt:
                print("\n\n👋 Interrupted!")
                break
            except Exception as e:
                error_msg = str(e)
                
                # Check for rate limit errors
                if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                    print(f"\n⏳ Rate limit hit! Please wait a moment and try again.")
                    print("💡 Tip: You can also try a different model in the code.\n")
                else:
                    print(f"\n❌ Error: {e}")
                    import traceback
                    traceback.print_exc()
                
                print("\nTry again or type 'quit' to exit.\n")
    
    finally:
        # Cleanup: Close the runners and MCP connections
        print("\n🧹 Cleaning up connections...")
        try:
            if hasattr(main_runner, 'close'):
                await main_runner.close()
            if hasattr(summarizer_runner, 'close'):
                await summarizer_runner.close()
            if hasattr(mcp_github, 'close'):
                await mcp_github.close()
            if hasattr(mcp_grafana, 'close'):
                await mcp_grafana.close()
            print("✅ Cleanup complete.")
        except Exception as e:
            print(f"⚠️ Cleanup warning: {e}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Exiting.")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()