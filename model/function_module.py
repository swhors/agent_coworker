"""
function_module

function의 정보 클래스
"""


class FunctionModule:
    def __init__(self, module, name, function):
        self.module = module
        self.name = name
        self.function = function
