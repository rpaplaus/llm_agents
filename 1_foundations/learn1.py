from agents import Agent, Runner
import dotenv
dotenv.load_dotenv(override=True)



agent = Agent(name="Assistant", instructions="You are a helpful assistant")

result = Runner.run_sync(agent, "tell me a joke.")
print(result.final_output)