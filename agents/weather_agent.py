import logging

import crewai.crews.crew_output
from crewai_tools import MCPServerAdapter
from mcp import StdioServerParameters
from loguru import logger

from lib.exceptions.not_found_prompt import NotFoundPrompt
from lib.configs import load_configs
from crewai import Agent, Task, Crew, LLM
import yaml

__module_name__ = "weather_agent"

local_interrupt = False
logging.getLogger('crewai').setLevel(logging.ERROR)

g_configs = load_configs()


def fint():
    global local_interrupt
    local_interrupt = True


def run(verbose=0):
    import os
    __local_interrupt = False
    os.environ["CREWAI_TRACING_ENABLED"] = "false"
    os.environ["OTEL_SDK_DISABLED"] = "true"
    g_configs["LLM"]["model"] = "ollama/qwen2.5:7b"
    exaone_llm = LLM(**g_configs["LLM"])
    if g_configs["mcp"]["client"]["is_remote"] == 0:
        server_params = StdioServerParameters(
            command = g_configs["mcp"]["client"]["direct"]["command"],
            args = g_configs["mcp"]["client"]["direct"]["args"],
        )
    else:
        server_params = g_configs["mcp"]["client"]["remote"]
    
    with open("./prompts/weather_agent.yml", "r") as fd:
        agent_prompts = yaml.safe_load(fd) or {}
        
    if "agent" not in agent_prompts or 'task' not in agent_prompts:
        raise NotFoundPrompt("프롬프트 파일이 없습니다. [weather_agent]")
    
    with MCPServerAdapter(server_params) as mcp_tools:
        if verbose > 0:
            logger.info("연결된 MCP 도구 목록:", [tool.name for tool in mcp_tools])
        chat_agent = Agent(**agent_prompts["agent"],
                           tools=mcp_tools,
                           llm=exaone_llm,
                           verbose=False)
        chat_task = Task(**agent_prompts["task"],
                         agent=chat_agent)
        crew = Crew(agents=[chat_agent], tasks=[chat_task], verbose=False)
        result = crew.kickoff()
        if isinstance(result, crewai.crews.crew_output.CrewOutput):
            print(f"\nAI 답변: {result}\n")
        else:
            bot_reply = (
                    result.raw
                    or (result.tasks_output[-1].raw if getattr(result, "tasks_output", None) else "")
                    or str(result)
            ).strip()
            logger.info("\nAI 답변:\n", bot_reply)
