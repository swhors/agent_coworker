import redis
from contextlib import closing
from collections.abc import Callable
from loguru import logger


def subscribe_mes(call_back_func: Callable,
                  interrupt_func: Callable,
                  host: str,
                  port: int,
                  db: int,
                  username: str,
                  password: str,
                  channel_name: str,
                  verbose=0) -> None:
    
    # noinspection PyArgumentList,PyTypeChecker
    with closing(redis.Redis(host=host,
                             port=port,
                             db=db,
                             password=password,
                             username=username,
                             decode_responses=True)) as redis_client:
        while not interrupt_func():
            try:
                result = redis_client.blpop(channel_name, timeout=1)
                if result:
                    call_back_func(metrics=result[1], verbose=verbose)
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error(e)
                break
