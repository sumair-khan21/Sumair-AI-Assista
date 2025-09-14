import os # ye ek module hy system related kam k liye env files se varaible  uthane k liye use hota hay
from dotenv import load_dotenv, find_dotenv
from typing import cast # hum code m btate hain k hamaray pas kis agent ya runner ki type kis cheez ki hoti chahiye isliye cast ko import kiya hy
import chainlit as cl
from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel
from agents.run import RunConfig


load_dotenv(find_dotenv(), override=True)

api_key = os.getenv('GEMINI_API_KEY')
base_url = os.getenv('BASE_URL')
model_name = os.getenv('GEMINI_MODEL_NAME')



# jb chat start hogi toh ye function run hoga
@cl.on_chat_start
async def start():

    client = AsyncOpenAI(api_key=api_key,base_url=base_url)
    model = OpenAIChatCompletionsModel(model=model_name, openai_client=client)

    config = RunConfig(
        model=model,
        model_provider=client
    )
   
    # user ki chat history or config ko [] m store kr rahe hain .set k methods se
    cl.user_session.set("chat history", [])
    cl.user_session.set("config", config)

    agent: Agent = Agent(
        name="Assistant",
        instructions="You are a helpful assisstant",
        model=model
    )

    cl.user_session.set("agent", agent)
    await cl.Message(content="Hello,this is AI Assista how can i help you today?").send()


@cl.on_message
async def main(message: cl.Message):
    msg = cl.Message(content="Thinking...")
    await msg.send()

   # uper jo humne agent and config ko [] m store kiya hay ab yaha per get kr rahe hain cast humne type checking k liye kiya hay.
    agent: Agent = cast(Agent, cl.user_session.get("agent"))
    config: RunConfig = cast(RunConfig, cl.user_session.get("config"))
    history = cl.user_session.get("chat history") or [] # agr chait history na mile toh empty array return hoga
    history.append({"role": "user", "content": message.content}) # new chats ko [] m store kr rahe hain

    try:
        # is mtlb agent kis history k sath run ho rha hy
        print("\n [CALLING_AGENT_WITH_CONTEXT]\n", history, "\n")

        result = Runner.run_sync(
            starting_agent=agent,
            input=history,
            run_config=config
        )

        #hamaray thinking waly message ko agent k response se update karega
        response_content = result.final_output
        msg.content = response_content
        await msg.update()

        # yaha per user or agent dono ki chat save ho rahi session m
        cl.user_session.set("chat history", result.to_input_list())

        print(f"User: {message.content}")
        print(f"Assistant: {response_content}")


    except Exception as e:
        msg.content = f"Error: {str(e)}"
        await msg.update()
        print(f"Error: {str(e)}")


