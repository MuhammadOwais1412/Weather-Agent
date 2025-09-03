import os
import asyncio
from dotenv import load_dotenv
from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled, function_tool

# Load the environment variables from the .env file
load_dotenv()
set_tracing_disabled(disabled=True)

gemini_api_key = os.getenv("GEMINI_API_KEY")
weather_api_key = os.getenv("WEATHER_API_KEY")

if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY is not set. Please ensure it is defined in your .env file.")

if not weather_api_key:
    raise ValueError("ERROR: WEATHER_API_KEY environment variable is not set.")

external_client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

model = OpenAIChatCompletionsModel(
    model="gemini-2.5-flash",
    openai_client=external_client
)

@function_tool
async def get_weather(city: str) -> str:
    """Fetch the weather for a given location.

    Args:
        city: The city to fetch the weather for.
    """
    print("get_weather tool fired ------>>")

    import httpx

    url = "https://api.weatherapi.com/v1/current.json"
    params = {
        "key": weather_api_key,
        "q": city,
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            return resp.json()
    except Exception as e:
       return "something went wrong"
    

agent: Agent = Agent(
    name="Weather Assistant",
    instructions="You are a helpful, user-friendly weather assistant. For every weather request you should call the get_weather tool to retrieve up-to-date data.",
    tools=[get_weather],
    model=model
)

async def main():
    
    prompt = input("Enter Your Question: ")
    result = await Runner.run(starting_agent=agent, input=prompt,)
    print(result.final_output)


asyncio.run(main())