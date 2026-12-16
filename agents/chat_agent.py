import logging
from mcp import StdioServerParameters
from crewai_tools import MCPServerAdapter
from agents.not_found_prompt import NotFoundPrompt
from main import is_main_run
from loguru import logger
import re
import yaml
from lib.configs import load_configs

__module_name__ = "chat_agent"

g_configs = load_configs()

local_interrupt = False
logging.getLogger('crewai').setLevel(logging.ERROR)

from mcp_tools.location import get_current_location_by_ip

g_verbose = 0

try:
    mic_waiting_sec = g_configs["app"]["mic_waiting_time_sec"] or 30
except KeyError:
    mic_waiting_sec = 30

sub_functions = {"위치": get_current_location_by_ip,
                 "location": get_current_location_by_ip,
                 "파일목록": get_current_location_by_ip,
                 "file list": get_current_location_by_ip}


def run():
    import os
    __local_interrupt = False
    os.environ["CREWAI_TRACING_ENABLED"] = "false"
    os.environ["OTEL_SDK_DISABLED"] = "true"
    from crewai import Agent, Task, Crew, LLM

    exaone_llm = LLM(**g_configs["llm"])
    if g_configs["mcp"]["client"]["is_remote"] == 0:
        server_params = StdioServerParameters(
            command = g_configs["mcp"]["client"]["direct"]["command"],
            args = g_configs["mcp"]["client"]["direct"]["args"],
        )
    else:
        server_params = g_configs["mcp"]["client"]["remote"]
    tool_llm_use = g_configs["app"]["use_tool_llm"] or False
    if tool_llm_use and "tool_llm" in g_configs:
        tool_llm = LLM(**g_configs["tool_llm"])
    else:
        tool_llm = None
    chat_history = []
    print("Starting crew...[Input exit to end conversation].]")

    with open("./prompts/chat_agent.yml") as fd:
        agent_prompts = yaml.safe_load(fd) or {}
    
    if "agent" not in agent_prompts or 'task' not in agent_prompts:
        raise NotFoundPrompt("프롬프트 파일이 없습니다. [weather_agent]")
    while is_main_run and not __local_interrupt:
        try:
            from lib.user_input import get_simultaneous_input
            user_input = get_simultaneous_input()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "quit"]:
                break
            found_items = re.findall("@@(.*?)@@", user_input)

            logger.info(f"found_items = {found_items}")
            logger.info(f'user_input: {user_input}')
            
            with MCPServerAdapter(server_params) as mcp_tools:
                logger.info("등록된 MCP 도구:", [tool.name for tool in mcp_tools])
                chat_agent = Agent(**agent_prompts['agent'],
                                   llm=exaone_llm,
                                   function_calling_llm=tool_llm,
                                   tools=mcp_tools,
                                   verbose=True if g_verbose == 1 else False)
                
                chat_task = Task(**agent_prompts['task'],
                                 agent=chat_agent)
                
                crew = Crew(agents=[chat_agent], tasks=[chat_task], verbose=True if g_verbose == 1 else False)
                
                result = crew.kickoff(inputs={"history": "\n".join(chat_history),
                                              "user_input": user_input,
                                              "found_items": found_items,})
                bot_reply = result.raw
                logger.info(f"\nAI : {bot_reply}")

                chat_history.append(f"I  : {user_input}")
                chat_history.append(f"AI : {bot_reply}")
                chat_history = chat_history[-20:]
        except KeyboardInterrupt as e:
            __local_interrupt = True
            logger.info(f"Stopping crew...[{e}]")
        except Exception as e:
            logger.error(e)
