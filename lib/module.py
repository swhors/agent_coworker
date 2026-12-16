import importlib
import inspect
import pkgutil

from agents import weather_agent
from model.function_module import FunctionModule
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
                module_lists.append(module)
        else:
            module_lists.append(module)
    return module_lists


def __get_function_by_mod(module, wanted_list: list|None=None, verbose: int = 0) -> dict:
    function_list = {}
    functions = __get_function(module=module)
    for func in functions:
        if verbose > 0:
            logger.info(f'{func}')
        if wanted_list and func in wanted_list:
            function_list[func] = FunctionModule(module=module.__name__,
                                                 name=func,
                                                 function=functions[func])
        elif not wanted_list:
            function_list[func] = FunctionModule(module=module.__name__,
                                                 name=func,
                                                 function=functions[func])
    if verbose > 0:
        logger.info(f'function_list : {function_list}')
    return function_list

def __get_functions(module_lists: list, wanted_list: list|None=None, verbose: int = 0) -> dict:
    function_list = {}
    for module in module_lists:
        functions = __get_function(module)
        if verbose > 0:
            logger.info(f'module : {module}. functions : {functions}')
        for func in functions:
            if verbose > 0:
                logger.info(f'{func} : {functions[func]}')
            if wanted_list and func in wanted_list:
                function_list[func] = FunctionModule(module=module.__name__,
                                                     name=func,
                                                     function=functions[func])
            elif not wanted_list:
                function_list[func] = FunctionModule(module=module.__name__,
                                                     name=func,
                                                     function=functions[func])
    if verbose > 0:
        logger.info(f'function_list : {function_list}')
    return function_list


def __get_functions_v2(module_lists: list, module_path: str, wanted_list: list|None=None, verbose: int = 0) -> dict:
    function_list = {}
    for module in module_lists:
        importlib.reload(module)
        file_path = "." + os.sep + module_path + (os.sep if module_path[-1] != os.sep else "") + module.__name__.split(".")[-1] + ".py"
        functions = __get_function_v2(module_path=file_path, module=module, verbose=verbose)
        for func in functions:
            if verbose > 0:
                logger.info(f'{func[0]} : {func[1]}')
            if not wanted_list:
                function_list[func[0]] = FunctionModule(module=module.__name__,
                                                        name=func[0],
                                                        function=func[1])
            elif wanted_list and func[0] in wanted_list:
                function_list[func[0]] = FunctionModule(module=module.__name__,
                                                        name=func[0],
                                                        function=func[1])
    if verbose > 0:
        logger.info(f'function_list : {function_list}')
    return function_list


def __get_modules_v2(module_path: str,
                     check_tag: str | None = None,
                     is_function=False,
                     verbose: int = 0) -> list|dict:
    importlib.invalidate_caches()
    module_lists = __get_module_list(module_path=module_path,
                                     check_tag=check_tag,
                                     verbose=verbose)
    if verbose > 0:
        logger.info(f'module_lists : {module_lists}')
    if is_function:
        return __get_functions_v2(module_lists=module_lists,
                                  module_path=module_path,
                                  verbose=verbose)
    return module_lists


def __get_modules(module_path: str,
                  check_tag: str | None = None,
                  is_function: object = False,
                  verbose=0) -> list|dict:
    """
    :param module_path: 모듈 파일의 경로
    :param check_tag: 확인할 태그
    :param is_function: 반환 값이 module인지 function인지에 대한 플래그
    ;return list|dict: If req is agents, will return list.
                       If req is function, will return dict.
    """
    module_lists = __get_module_list(module_path=module_path,
                                     check_tag=check_tag,
                                     verbose=verbose)
    if verbose > 0:
        logger.info(f'module_lists : {module_lists}')
    if is_function:
        return __get_functions(module_lists=module_lists, verbose=verbose)

    return module_lists


def get_tools(verbose=0) -> list|dict:
    return __get_modules(module_path="mcp_tools",
                         check_tag=None,
                         is_function=True,
                         verbose=verbose)


def get_tools_v2(verbose=0) -> list|dict:
    return __get_modules_v2(module_path="mcp_tools",
                            check_tag=None,
                            is_function=True,
                            verbose=verbose)


def get_agents(verbose=0) -> dict:
    module_lists = __get_module_list(module_path="agents",
                                     check_tag=None,
                                     verbose=verbose)
    wanted_list = ['run', 'fint']
    agent_list = {}
    if verbose > 0:
        logger.info(f'module_lists : {module_lists}')
    for module in module_lists:
        module_name = module.__name__.split(".")[-1]
        function_lists = __get_function_by_mod(module=module, wanted_list=wanted_list, verbose=verbose)
        for func in function_lists:
            logger.info(f'{module}, {func}, {function_lists[func].function}')
            if module_name not in agent_list:
                agent_list[module_name] = {}
            agent_list[module_name][func] = function_lists[func].function
    return agent_list


def print_agent_list(agents) -> None:
    if len(agents) > 0:
        print(f"Installed agents : {len(agents)}")
        for agent in agents:
            print(f' - {agent}')
    else:
        print("No agents installed")


if __name__ == "__main__":
    import os
    print(os.getcwd())
    # tools = get_tools_v2(verbose=0)
    # print(tools)
    agents = get_agents(verbose=1)
    print(agents)
