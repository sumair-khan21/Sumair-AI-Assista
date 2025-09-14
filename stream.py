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

    # streaming m history chahiye hoti hy kyun k sync m wo phle pora response apne pas generate kr leta hy phr output ata hy lekin yaha per chunks m kam hoga toh history k ander user ka input hona chahiye stream m har word ka ek token hota hy
    history = cl.user_session.get("chat history") or [] # agr chait history na mile toh empty array return hoga
    history.append({"role": "user", "content": message.content}) # new chats ko [] m store kr rahe hain

    
    msg = cl.Message(content="")
    await msg.send()

   # uper jo humne agent and config ko [] m store kiya hay ab yaha per get kr rahe hain cast humne type checking k liye kiya hay.
    agent: Agent = cast(Agent, cl.user_session.get("agent"))
    config: RunConfig = cast(RunConfig, cl.user_session.get("config"))
   
    try:
        # is mtlb agent kis history k sath run ho rha hy
        print("\n [CALLING_AGENT_WITH_CONTEXT]\n", history, "\n")

        result = Runner.run_streamed(agent, history, run_config=config)
        # ab run_streamed mujhe ek ek token m answer karega one by one stream krwana padega token ko
        async for event in result.stream_events(): # yaha per token ka ek ek part milega or UI per print hoga
            if event.type == "raw_response_event" and hasattr(event.data, "delta"): # iska mtlb hy agr agent ne koi new token ya word diya hy toh is m se filter kr k UI per send karo
                token = event.data.delta # ab jo bhi new word ya token ayega wo is token k variable m store hota rahega 
                await msg.stream_token(token) # jo new word ya token milega wo UI per update karega

        history.append({"role": "assistant", "content": msg.content})
        cl.user_session.set("chat history", history) # yaha per agent ka complete response sesion m save hoga




        print(f"User: {message.content}")
        print(f"Assistant: {msg.content}")


    except Exception as e:
        # await msg.update(f"Error: {str(e)}")
        msg.content = f"Error: {str(e)}"
        await msg.update()
        print(f"Error: {str(e)}")


