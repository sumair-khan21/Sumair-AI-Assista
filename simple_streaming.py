from dotenv import load_dotenv, find_dotenv
import os
from agents import set_tracing_disabled, OpenAIChatCompletionsModel, Agent,Runner
from openai.types.responses import ResponseTextDeltaEvent

# from agents.extensions import ResponseTextDeltaEvent 
from openai import AsyncOpenAI
import asyncio

# set_tracing_disabled(True)
load_dotenv(find_dotenv(), override=True)

api_key = os.getenv('GEMINI_API_KEY')
base_url = os.getenv('BASE_URL')
model_name = os.getenv('GEMINI_MODEL_NAME')
# openai_api_key = os.get.env('OPENAI_API_KEY')

client = AsyncOpenAI(api_key=api_key,base_url=base_url)
model = OpenAIChatCompletionsModel(model=model_name, openai_client=client)


helper_agent = Agent(
    name="Helper Agent",
    instructions="You are the helpful agent you can solve all the queries.",
    model=model
)

# async def stream_agent():
#     result = Runner.run_streamed(
#         starting_agent=helper_agent,
#         input="Which is the most popular programming langangue?"
#     )

#     async for event in result.stream_events():
#         print(f"\n [Event]: {event}\n")

# asyncio.run(stream_agent())


async def stream_agent():
    result = Runner.run_streamed(
        starting_agent=helper_agent,
        input="Which is the most popular programming langangue?"
    )

    async for event in result.stream_events():
        if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
            print(f"\n [Data]: {event.data.delta}")

asyncio.run(stream_agent())