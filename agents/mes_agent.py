from lib.configs import load_configs
import logging
from loguru import logger

__module_name__ = "chat_agent"

g_configs = load_configs()

local_interrupt = False
logging.getLogger('crewai').setLevel(logging.ERROR)

g_verbose = 0

try:
    mic_waiting_sec = g_configs["app"]["mic_waiting_time_sec"] or 30
except KeyError:
    mic_waiting_sec = 30


def fint():
    global local_interrupt
    local_interrupt = True


def get_local_interrupt() -> bool:
    global local_interrupt
    return local_interrupt


def mes_agent_cb(metrics: dict, verbose=0):
    global local_interrupt
    global g_verbose
    global g_configs
    if verbose:
        logger.info(metrics)


def run(verbose=0):
    from lib.redis_util import subscribe_mes
    if verbose:
        logger.info(g_configs['redis']['0'])
    subscribe_mes(call_back_func=mes_agent_cb, interrupt_func=get_local_interrupt, **g_configs['redis']['0'], verbose=verbose)
