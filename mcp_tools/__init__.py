from mcp.server.fastmcp import FastMCP
from model.function_module import FunctionModule
from loguru import logger
from threading import RLock

rlock_tool_list = RLock()

def init_tools(verbose=0) -> dict|list:
    from lib.module import get_tools
    with rlock_tool_list as lock:
        return get_tools(verbose=verbose)


g_tool_list = init_tools(verbose=1)


def load_tools(mcp_handle: FastMCP, tool_names_list, verbose=0):
    """
    :param mcp_handle: FastMCP handle
    :param tool_names_list: tool names
    :param verbose: debug level
    :return: None
    """
    tool: FunctionModule
    if not tool_names_list:
        for tool_name in g_tool_list:
            logger.info(f"Loading tool {tool_name}")
            mcp_handle.add_tool(g_tool_list[tool_name].function)
    else:
        for tool_name in tool_names_list:
            if tool_name in g_tool_list:
                if verbose:
                    logger.info(f"Loading tool {tool_name}")
                mcp_handle.add_tool(g_tool_list[tool_name].function)
