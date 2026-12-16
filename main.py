import sys
from signal import signal, SIGTERM
from loguru import logger
import argparse
import time
from lib.module import get_agents

is_main_run = True

g_agents = get_agents()


def signal_handler(_signal, _frame):
    global is_main_run
    logger.info(f"Stopping crew...[{is_main_run}/{_signal}]")
    is_main_run = False
    for agent in g_agents:
        if 'fint' in agent:
            agent['fint']()
    time.sleep(5)
    sys.exit(0)


def main():
    signal(SIGTERM, handler=signal_handler)
    parser = argparse.ArgumentParser()
    parser.add_argument("-a", "--agent",
                        dest="agent", default="_",
                        type=str, help="Agent to run")
    parser.add_argument("-l", "--list",
                        dest="list", help="list available agents")
    parser.add_argument("--verbose",
                        dest="verbose", help="debug level",
                        default=0, type=int)
    args = parser.parse_args()

    try:
        verbose = int(args.verbose)
    except (ValueError, TypeError):
        verbose = 0

    if args.list:
        from lib.module import print_agent_list
        print_agent_list(g_agents)
    else:
        if args.agent in g_agents:
            if 'run' in g_agents[args.agent]:
                g_agents[args.agent]['run'](verbose=verbose)
            else:
                logger.error(f"Agent {args.agent} not available")
        else:
            logger.error(f"Unknown agents: {args.agent}")


if __name__ == "__main__":
    main()
