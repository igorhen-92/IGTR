import time
import functools
from typing import Any, Callable, Type, Tuple
from src.utils.logger import base_logger as logger

def retry(
    exceptions: Tuple[Type[Exception], ...], 
    tries: int = 3, 
    delay: float = 1.0, 
    backoff: float = 2.0
) -> Callable:
    """
    Experimental Retry decorator with exponential backoff.
    Addresses the 'fragile provider' reservation by mitigating transient IO errors.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            _tries, _delay = tries, delay
            while _tries > 1:
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    logger.warning(
                        f"Retrying {func.__name__} in {_delay}s due to {e}. "
                        f"Remaining tries: {_tries-1}"
                    )
                    time.sleep(_delay)
                    _tries -= 1
                    _delay *= backoff
            return func(*args, **kwargs)
        return wrapper
    return decorator
