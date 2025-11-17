import time
from typing import Callable, Any
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)
import google.api_core.exceptions


class RateLimiter:
    def __init__(self, delay_between_calls: float = 2.0):
        self.delay_between_calls = delay_between_calls
        self.last_call_time = 0
    
    def wait(self):
        current_time = time.time()
        time_since_last_call = current_time - self.last_call_time
        
        if time_since_last_call < self.delay_between_calls:
            sleep_time = self.delay_between_calls - time_since_last_call
            time.sleep(sleep_time)
        
        self.last_call_time = time.time()


def retry_with_exponential_backoff(max_attempts: int = 5):
    return retry(
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((
            google.api_core.exceptions.ResourceExhausted,
            google.api_core.exceptions.ServiceUnavailable,
            google.api_core.exceptions.DeadlineExceeded,
            Exception
        )),
        reraise=True
    )
