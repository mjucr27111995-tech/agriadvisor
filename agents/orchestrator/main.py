"""AgriAdvisor entry point — runs the multi-agent system interactively."""

import asyncio
import time

from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.orchestrator.agent import orchestrator_agent

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 15


async def run_interactive() -> None:
    runner = InMemoryRunner(agent=orchestrator_agent, app_name="agriadvisor")
    session = await runner.session_service.create_session(
        app_name="agriadvisor", user_id="farmer"
    )

    print("\n🌾 AgriAdvisor — Agricultural Advisory System")
    print("=" * 50)
    print("Ask me anything about farming: crops, pests, weather, markets, or supplies.")
    print("Type 'quit' to exit.\n")

    while True:
        user_input = input("👨‍🌾 Farmer: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("\n🙏 Thank you for using AgriAdvisor. Happy farming!")
            break
        if not user_input:
            continue

        message = types.Content(
            role="user", parts=[types.Part(text=user_input)]
        )

        for attempt in range(MAX_RETRIES):
            try:
                print("\n🤖 AgriAdvisor: ", end="", flush=True)
                async for event in runner.run_async(
                    user_id="farmer", session_id=session.id, new_message=message
                ):
                    if event.content and event.content.parts:
                        for part in event.content.parts:
                            if part.text:
                                print(part.text, end="", flush=True)
                print("\n")
                break
            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                    if attempt < MAX_RETRIES - 1:
                        wait = RETRY_DELAY_SECONDS * (attempt + 1)
                        print(f"\n⏳ Rate limited. Waiting {wait}s before retry ({attempt + 1}/{MAX_RETRIES})...", flush=True)
                        await asyncio.sleep(wait)
                    else:
                        print(f"\n❌ Rate limit exceeded after {MAX_RETRIES} attempts. Wait a minute and try again.")
                else:
                    print(f"\n❌ Error: {error_msg[:200]}")
                    break


def main() -> None:
    asyncio.run(run_interactive())


if __name__ == "__main__":
    main()
