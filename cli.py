import argparse

from agent import ComputerUseAgent
from browser import PlaywrightComputer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True, help="Task for the agent")
    parser.add_argument("--initial-url", help="Optional URL to open first")
    args = parser.parse_args()
    computer = PlaywrightComputer(args.initial_url)
    agent = ComputerUseAgent(computer)
    try:
        agent.run(args.query)
    finally:
        computer.close()


if __name__ == "__main__":
    main()
