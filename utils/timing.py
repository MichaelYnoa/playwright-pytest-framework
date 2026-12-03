"""Measure user-visible response times and hold them to a budget."""

import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

import allure


@dataclass
class Timing:
    action: str
    elapsed_ms: float = 0.0

    def assert_within(self, budget_ms: int):
        assert self.elapsed_ms <= budget_ms, (
            f"'{self.action}' took {self.elapsed_ms:.0f} ms, budget is {budget_ms} ms"
        )


@contextmanager
def measure(action: str) -> Iterator[Timing]:
    """Time the block (start the action, then wait for its visible result) and report it."""
    timing = Timing(action)
    start = time.perf_counter()
    yield timing
    timing.elapsed_ms = (time.perf_counter() - start) * 1000
    allure.dynamic.parameter(f"{action} (ms)", round(timing.elapsed_ms))
    with allure.step(f"{action}: {timing.elapsed_ms:.0f} ms"):
        pass
