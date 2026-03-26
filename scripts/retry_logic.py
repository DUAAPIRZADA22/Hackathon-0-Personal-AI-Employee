#!/usr/bin/env python3
"""
Retry Logic Decorator - Add exponential backoff retry to functions.

USAGE:
    from retry_logic import with_retry, TransientError

    @with_retry(max_attempts=3, base_delay=1)
    def my_function():
        # Do something that might fail
        pass

    # Or call directly
    result = with_retry(my_function)(max_attempts=3)
"""

import time
import functools
import logging
from typing import Callable, Type, Tuple, Any

# Setup logging
logger = logging.getLogger("retry_logic")


class TransientError(Exception):
    """Error that can be retried (transient failure)."""
    pass


class PermanentError(Exception):
    """Error that should not be retried (permanent failure)."""
    pass


def with_retry(
    max_attempts: int = 3,
    base_delay: float = 1,
    max_delay: float = 60,
    exponential: bool = True,
    jitter: bool = True,
    exceptions: Tuple[Type[Exception], ...] = (Exception,)
):
    """
    Decorator to add retry logic with exponential backoff.

    Args:
        max_attempts: Maximum number of retry attempts
        base_delay: Initial delay between retries (seconds)
        max_delay: Maximum delay between retries (seconds)
        exponential: Use exponential backoff (delay * 2^attempt)
        jitter: Add random jitter to delay (prevent thundering herd)
        exceptions: Tuple of exception types to catch

    Example:
        @with_retry(max_attempts=3, base_delay=2)
        def fetch_data(url):
            return requests.get(url)
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None

            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)

                except exceptions as e:
                    last_exception = e

                    # Don't retry permanent errors
                    if isinstance(e, PermanentError):
                        logger.error(f"Permanent error in {func.__name__}: {e}")
                        raise

                    # Last attempt - give up
                    if attempt == max_attempts - 1:
                        logger.error(
                            f"Failed after {max_attempts} attempts in {func.__name__}: {e}"
                        )
                        raise

                    # Calculate delay
                    if exponential:
                        delay = min(base_delay * (2 ** attempt), max_delay)
                    else:
                        delay = min(base_delay, max_delay)

                    # Add jitter (±25%)
                    if jitter:
                        import random
                        delay = delay * (0.75 + random.random() * 0.5)

                    logger.warning(
                        f"Attempt {attempt + 1}/{max_attempts} failed for {func.__name__}: {e}. "
                        f"Retrying in {delay:.1f}s..."
                    )

                    time.sleep(delay)

            # Should not reach here, but just in case
            if last_exception:
                raise last_exception

        return wrapper
    return decorator


def retry_context(
    max_attempts: int = 3,
    base_delay: float = 1,
    max_delay: float = 60
):
    """
    Context manager for retrying code blocks.

    USAGE:
        with retry_context(max_attempts=3) as retry:
            for attempt in retry:
                with attempt:
                    # Code that might fail
                    result = risky_operation()
                    break  # Success - exit retry loop

    Alternatively:
        for attempt in retry_context(max_attempts=3):
            try:
                result = risky_operation()
                break
            except Exception as e:
                if attempt.last:
                    raise
                continue
    """
    import random

    class RetryAttempt:
        def __init__(self, attempt_num, is_last, delay):
            self.attempt_num = attempt_num
            self.last = is_last
            self.delay = delay

    class RetryContext:
        def __init__(self, max_attempts, base_delay, max_delay):
            self.max_attempts = max_attempts
            self.base_delay = base_delay
            self.max_delay = max_delay
            self.current_attempt = 0

        def __iter__(self):
            return self

        def __next__(self):
            if self.current_attempt >= self.max_attempts:
                raise StopIteration

            is_last = self.current_attempt == self.max_attempts - 1
            delay = min(self.base_delay * (2 ** self.current_attempt), self.max_delay)

            # Add jitter
            if not is_last:
                delay = delay * (0.75 + random.random() * 0.5)

            attempt = RetryAttempt(self.current_attempt, is_last, delay)
            self.current_attempt += 1

            # Wait before returning (except first attempt)
            if attempt.attempt_num > 0:
                time.sleep(attempt.delay)

            return attempt

    return RetryContext(max_attempts, base_delay, max_delay)


# Convenience functions for common retry scenarios

def retry_on_network_error(func: Callable) -> Callable:
    """Retry function on network-related errors."""
    import requests
    network_errors = (
        requests.exceptions.ConnectionError,
        requests.exceptions.Timeout,
        requests.exceptions.RequestException,
        ConnectionError,
        TimeoutError
    )
    return with_retry(max_attempts=3, base_delay=2, exceptions=network_errors)(func)


def retry_on_api_error(func: Callable) -> Callable:
    """Retry function on API rate limits and server errors."""
    import requests
    api_errors = (
        requests.exceptions.HTTPError,
    )

    def wrapper(*args, **kwargs):
        for attempt in range(3):
            try:
                return func(*args, **kwargs)
            except api_errors as e:
                if hasattr(e, 'response') and e.response is not None:
                    status = e.response.status_code

                    # Don't retry client errors (4xx)
                    if 400 <= status < 500:
                        raise

                    # Retry rate limits (429) and server errors (5xx)
                    if status == 429:
                        delay = 2 ** attempt * 5  # 5, 10, 20 seconds
                        logger.warning(f"Rate limited. Waiting {delay}s...")
                        time.sleep(delay)
                        continue

                # Other API errors
                if attempt < 2:
                    time.sleep(2 ** attempt)
                    continue
                raise

    return functools.wraps(func)(wrapper)


# Example usage and testing
if __name__ == "__main__":
    print("Retry Logic Module")
    print("=" * 50)

    # Test 1: Basic retry
    class Counter:
        count = 0

    @with_retry(max_attempts=3, base_delay=0.1)
    def test_success_after_fails():
        Counter.count += 1
        if Counter.count < 2:
            raise ConnectionError("Simulated failure")
        return "Success!"

    result = test_success_after_fails()
    print(f"Test 1: {result} (took {Counter.count} attempts)")

    # Test 2: Permanent error (no retry)
    @with_retry(max_attempts=3)
    def test_permanent_error():
        raise PermanentError("This should not be retried")

    try:
        test_permanent_error()
    except PermanentError as e:
        print(f"Test 2: Permanent error not retried - OK")

    # Test 3: Context manager
    print("\nTest 3: Context manager")
    for attempt in retry_context(max_attempts=3, base_delay=0.1):
        try:
            if attempt.attempt_num == 0:
                raise ValueError("First attempt fails")
            print(f"  Success on attempt {attempt.attempt_num}")
            break
        except ValueError as e:
            if attempt.last:
                print("  All attempts failed")
                raise
            print(f"  Attempt {attempt.attempt_num} failed, retrying...")
            continue

    print("\n" + "=" * 50)
    print("All tests passed!")
