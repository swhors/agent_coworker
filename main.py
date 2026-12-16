import sys
from signal import signal, SIGTERM
from loguru import logger
import argparse
import time

is_main_run = True


def signal_handler(_signal, _frame):
    global is_main_run
    logger.info(f"Stopping crew...[{is_main_run}/{_signal}]")
    is_main_run = False
    time.sleep(5)
    sys.exit(0)


def main():
    signal(SIGTERM, handler=signal_handler)
    parser = argparse.ArgumentParser()
    parser.add_argument("-a", "--agent", dest="agent", default="_", type=str, help="Agent to run")
    parser.add_argument("-l", "--list", dest="list", action="store_true", help="list available agents")

    args = parser.parse_args()
    if args.list:
        from lib.module import print_agent_list
        print_agent_list()
    else:
        match args.agent:
            case "weather_agent":
                from agents.weather_agent import run
                run()
            case "chat_agent":
                from agents.chat_agent import run
                run()
            case _:
                logger.error(f"Unknown agents: {args.module}")


if __name__ == "__main__":
    main()
