"""
CLI entry-point — run the bank support agent from the terminal.

Usage:
    python -m bank_support.main
"""

from langchain_core.messages import HumanMessage

from bank_support.graph import graph


def run_query(query: str) -> str:
    """Run a single user query through the agent graph and return the final response."""
    result = graph.invoke(
        {
            "messages": [HumanMessage(content=query)],
            "category": "",
            "ticket_id": "",
        }
    )
    # The last AI message is the final answer
    return result["messages"][-1].content


def interactive_loop() -> None:
    """Simple REPL that lets you chat with the agent in the terminal."""
    print("=" * 60)
    print("  SmartBank Customer Support Agent")
    print("  Type 'quit' or 'exit' to leave.")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n🧑 You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in {"quit", "exit", "q"}:
            print("Goodbye!")
            break

        response = run_query(user_input)
        print(f"\n🤖 Agent:\n{response}")


if __name__ == "__main__":
    interactive_loop()
