"""
check_tools.py

1븐미디 mcp_tools에 새로운 기능이 추가되었는지 확인합니다.
"""
import sys
from loguru import logger
from mcp.server.fastmcp import FastMCP
from typing import cast, Any


def check_tools(mcp_handle: FastMCP, verbose=0):
    from mcp_tools import g_tool_list, rlock_tool_list
    from lib.module import get_tools_v2

    cur_tool_list = get_tools_v2(verbose=verbose)
    if verbose > 0:
        logger.info(f'cur_tool_list = {cur_tool_list}')
    tool_names = list(g_tool_list.keys())
    cur_tool_names = list(cast(dict[Any, Any], cur_tool_list).keys())
    for tool in cur_tool_list:
        logger.info(f'find tools: {tool}')
        if tool not in tool_names:
            logger.info(f'new tools: {tool}')
            try:
                mcp_handle.add_tool(cur_tool_list[tool].function)
                g_tool_list[tool] = cur_tool_list[tool]
            except Exception as e:
                logger.error(f'tool error: {tool}, {e}')
    logger.info(f'current g_tool_list => {g_tool_list}')
    for tool in tool_names:
        logger.info(f'-- tools: {tool}')
        if tool not in cur_tool_names:
            try:
                logger.info(f'tool will remove: {tool}')
                mcp_handle.remove_tool(tool)
            except Exception as e:
                logger.error(f'tool error: {tool}, {e}')
            g_tool_list.pop(tool)
            logger.info(f'tool removed: {tool}')