import json
from lib.location import get_current_location_by_ip
from mcp_main import g_verbose
from loguru import logger


def get_current_location() -> str:
    _location = get_current_location_by_ip()
    if g_verbose > 0:
        logger.info(_location)
    return json.dumps(_location)

