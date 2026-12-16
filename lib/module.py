import importlib
import inspect
import pkgutil
from model.mcp_tool import MCPTool
from loguru import logger


def __get_function(module) -> dict:
    return {
            name: func
            for name, func in inspect.getmembers(module, inspect.isfunction)
            if func.__module__ == module.__name__
            }


def __get_function_v2(module_path: str, module, verbose: int = 0) -> list:
    import re
    function_list = []
    with open(module_path, "r") as fd:
        line = fd.readline()
        while line:
            if line.startswith("def"):
                functions = re.findall(pattern=r'def ([0-9a-zA-Z\_\-]+)\(', string=line)
                for func in functions:
                    func_obj = getattr(module, func)
                    if callable(func_obj):
                        function_list.append((func, func_obj))
            line = fd.readline()
        if verbose > 0:
            logger.info(f'function_list : {function_list}')
        return function_list


def __get_module_list(module_path: str, check_tag: str| None=None, verbose: int = 0) -> list:
    module_lists = []
    for _, module_name, _ in pkgutil.iter_modules(path=[module_path]):
        module = importlib.import_module(f"{module_path}.{module_name}")
        if verbose > 0:
            logger.info(f'agents : {module.__name__}, {module}')
        if check_tag:
            if hasattr(module, "__module_name__"):
                module_lists.append(module.__module_name__)
        else:
            module_lists.append(module)
    return module_lists


def __get_modules_v2(module_path: str,
                     check_tag: str | None = None,
                     is_function=False,
                     verbose: int = 0) -> list|dict:
    importlib.invalidate_caches()
    module_lists = __get_module_list(module_path=module_path, check_tag=check_tag, verbose=verbose)
    if verbose > 0:
        logger.info(f'module_lists : {module_lists}')
    if is_function:
        function_list = {}
        for module in module_lists:
            import os
            importlib.reload(module)
            file_path = "." + os.sep + module_path + (os.sep if module_path[-1] != os.sep else "") + module.__name__.split(".")[-1] + ".py"
            functions = __get_function_v2(module_path=file_path, module=module, verbose=verbose)
            for func in functions:
                if verbose > 0:
                    logger.info(f'{func[0]} : {func[1]}')
                function_list[func[0]] = MCPTool(module=module.__name__,
                                              name=func[0],
                                              function=func[1])
        if verbose > 0:
            logger.info(f'function_list : {function_list}')
        return function_list
    return module_lists


def __get_modules(module_path: str,
                  check_tag: str | None = None,
                  is_function: object = False,
                  is_not_lambda=True,
                  verbose=0) -> list|dict:
    """
    :param module_path: 모듈 파일의 경로
    :param check_tag: 확인할 태그
    :param is_function: 반환 값이 module인지 function인지에 대한 플래그
    ;return list|dict: If req is agents, will return list.
                       If req is function, will return dict.
    """
    module_lists = __get_module_list(module_path=module_path, check_tag=check_tag, verbose=verbose)
    if verbose > 0:
        logger.info(f'module_lists : {module_lists}')
    if is_function:
        function_list = {}
        for module in module_lists:
            functions = __get_function(module)
            for func in functions:
                if verbose > 0:
                    logger.info(f'{func} : {functions[func]}')
                function_list[func] = MCPTool(module=module.__name__,
                                              name=func,
                                              function=functions[func])
        if verbose > 0:
            logger.info(f'function_list : {function_list}')
        return function_list

    return module_lists


def get_tools(verbose=0) -> list|dict:
    return __get_modules(module_path="mcp_tools",
                         check_tag=None,
                         is_function=True,
                         is_not_lambda=True,
                         verbose=verbose)


def get_tools_v2(verbose=0) -> list|dict:
    return __get_modules_v2(module_path="mcp_tools",
                            check_tag=None,
                            is_function=True,
                            verbose=verbose)


def get_agents(verbose=0) -> list|dict:
    return __get_modules(module_path="agents",
                         check_tag=None,
                         is_function=False,
                         verbose=verbose)


def print_agent_list() -> None:
    agents = get_agents()
    if len(agents) > 0:
        print(f"Installed agents : {len(agents)}")
        for agent in agents:
            print(f' - {agent.__name__}')
    else:
        print("No agents installed")


if __name__ == "__main__":
    import os
    print(os.getcwd())
    tools = get_tools_v2(verbose=0)
    print(tools)
