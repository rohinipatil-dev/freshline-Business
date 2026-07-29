"""Live intent classification spot-check against Azure OpenAI."""

from src.agents.intent_agent import IntentAgent
from src.db.db_connection import close_pool

agent = IntentAgent()
for text in [
    "Empty the cart. I want to build the order fresh.",
    "All items",
    "clear my order",
    "remove the red bull",
    "2 boxes of tomatoes",
]:
    result = agent.classify(text)
    print(f"{text!r} -> {result.intent} {result.items}")

close_pool()
