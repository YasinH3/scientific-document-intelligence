from src.agents.agent import run_agent


def main():

    while True:

        question = input("\nUser: ")

        if question.lower() == "exit":
            break

        result = run_agent(question)

        print("\nAgent:", result["answer"])
        print("\nTools:", result["tools_used"])


if __name__ == "__main__":
    main()