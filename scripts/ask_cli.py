import json
import sys

from app.ask import ask


def main() -> None:
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
    else:
        question = input("Question: ")
    result = ask(question)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()