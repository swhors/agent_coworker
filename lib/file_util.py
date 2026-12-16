"""
file_util.py

"""
import os
from loguru import logger
from pathlib import Path


get_file_tree_ex = lambda root_path : {f.name: (True, {}) if f.is_file() else (False, get_file_tree_ex(f)) for f in root_path.iterdir()}


def print_files_dict(file_list: dict, tab_count = 0, tab_str = '\t') -> None:
    for _file in file_list:
        logger.info(f"{tab_str * tab_count}{_file}")
        if not file_list[_file][0]:
            print_files_dict(file_list[_file][1], tab_count=(tab_count + 1), tab_str=tab_str)


def get_file_tree(parent_path: str|None|Path, path: Path, allowed_exts=None, verbose=0):
    try:
        if allowed_exts is None:
            allowed_exts = []
        _file_list = []
        if verbose > 0:
            logger.info(f"parent_path = {parent_path} #0")
            logger.info(f"path        = {path}")
        # if isinstance(parent_path, Path):
        #     parent_path = str(parent_path)
        if not parent_path:
            parent_path = path
        else:
            if isinstance(parent_path, Path):
                parent_path /= path
            else:
                if parent_path.endswith('/'):
                    parent_path += str(path)
                else:
                    parent_path += os.sep + str(path)
        if verbose > 0:
            logger.info(f"Getting file list from #1 {parent_path}")
        for f in path.iterdir():
            if f.is_dir():
                if verbose > 0:
                    logger.info(f"{f} => sub folder")
                sub_dirs = get_file_tree(parent_path=parent_path, path=f, allowed_exts=allowed_exts)
                _file_list.extend(sub_dirs)
            else:
                if verbose > 0:
                    logger.info(f"{f} / {f.name}=> file")
                if allowed_exts:
                    logger.info(f"{f} / {f.name}=> {allowed_exts}")
                    if f.name.split('.')[-1] in allowed_exts:
                        _file_list.append(f)
                else:
                    _file_list.append(str(f))
        return _file_list
    except Exception as e:
        logger.error(e)
    return []
