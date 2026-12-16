from pathlib import PosixPath, WindowsPath, Path
import os
from loguru import logger
from lib.file_util import get_file_tree
# from mcp_main import g_verbose

def get_file_list(root_path: str, allowed_exts: list|None=None, verbose=0) -> list:
    if not isinstance(verbose, int):
        try:
            verbose = int(verbose)
        except (ValueError, TypeError):
            verbose = 0
        
    if root_path == ".":
        root_path = os.getcwd().removesuffix('/')
    if os.name == 'nt':
        root = WindowsPath(root_path)
    else:
        root = PosixPath(root_path)
    if verbose > 0:
        logger.info(f"Root Path : {root}")
    _file_list = get_file_tree(parent_path=None, path=root, allowed_exts=allowed_exts, verbose=verbose)
    if verbose > 0:
        logger.info(f"_file_list : {_file_list}")
    return _file_list


if __name__ == "__main__":
    root_path = '/Users/wonseo/Documents'
    verbose = 1
    allowed_exts = ['jpg', 'png', 'jpeg']
    file_list = get_file_list(root_path=root_path, allowed_exts=allowed_exts, verbose=verbose)
    logger.info(f"Found {len(file_list)} files.")
    logger.info(f"File List : \r")
    for _file in file_list:
        logger.info(f"\t{_file}")
