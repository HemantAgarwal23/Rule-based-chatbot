from __future__ import annotations

from chatbot import RuleBasedChatbot


def main() -> None:
    bot = RuleBasedChatbot.from_json_file("rules.json")
    bot_name = bot.rules.get("bot_name", "Bot")

    print(f"{bot_name}: Ready. Type 'quit' to stop.")
    while True:
        try:
            user = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        result = bot.reply(user)
        print(f"{bot_name}: {result.response}")
        if result.end_conversation:
            break


if __name__ == "__main__":
    main()

