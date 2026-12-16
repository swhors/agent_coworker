import argparse
from loguru import logger
from mcp.server.fastmcp import FastMCP
from lib.configs import load_configs
import psutil
import os
from typing import Literal, cast
from apscheduler.schedulers.background import BackgroundScheduler


TransportType = Literal["stdio", "sse", "streamable-http"]
current_process = psutil.Process(os.getpid())
parent_process = current_process.parent()
logger.info(f"parent_process  : {parent_process}")
logger.info(f"current_process : {current_process}")
g_verbose = 0

if "python" in parent_process.name().lower():
    print(">> 다른 파이썬 프로세스에 의해 서브 프로세스로 실행되었습니다.")
    g_configs = {'mcp':{'server':{'transport':'stdio'}}}
    scheduler = None
else:
    print(">> 터미널(사용자)에서 직접 실행되었습니다.")
    g_configs = load_configs()
    scheduler = BackgroundScheduler({'apscheduler.job_defaults.max_instances': 2})

# MCP 서버 인스턴스 생성
mcp_handle = FastMCP("LocalInfoServer",
                     host=g_configs["mcp"]["server"]["bind"],
                     port=int(g_configs["mcp"]["server"]["port"]))

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("-t", "--tools", dest="tools", default="", help="tools")
    parser.add_argument("-v", "--verbose", dest="verbose", default=0, type=int, help="debug level")
    return parser.parse_args()

if __name__ == "__main__":
    from mcp_tools import load_tools
    args = parse_args()
    tool_list = []
    if len(args.tools) > 0:
        tool_list = args.tools.split(",")
        logger.info(f"tool_list: {tool_list}")
    else:
        logger.info(f"tool_list: all tools")
    load_tools(mcp_handle, tool_list)
    g_verbose = g_configs["app"]["verbose"] if "app" in g_configs and "verbose" in g_configs["app"] else 0
    g_verbose = args.verbose if args.verbose > 0 else g_verbose
    try:
        if 'bind' in g_configs["mcp"]["server"]:
            mcp_handle.settings.host = g_configs["mcp"]["server"]["bind"]
        if 'port' in g_configs["mcp"]["server"]:
            mcp_handle.settings.port = int(g_configs["mcp"]["server"]["port"])
        raw_transport = g_configs["mcp"]["server"]["transport"]
        transport = cast(TransportType,raw_transport)
        if scheduler:
            from mcp_cron_jobs import add_job
            add_job(scheduler=scheduler, mcp_handle=mcp_handle, verbose=g_verbose)
            scheduler.start()
        mcp_handle.run(transport=transport)
    except KeyboardInterrupt:
        logger.info("User interrupt....")
        exit(0)
    except Exception as e:
        logger.error(e)
    exit(0)
