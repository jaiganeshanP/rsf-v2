"""AI Provider Resilience & Circuit Breaker (Capability 13)

Protects against upstream AI provider outages (503s, timeouts, rate limits)
with automatic retries, backoff, circuit breaker trip, and offline fallback.
"""
from __future__ import annotations

import time
from typing import Any, Callable


class CircuitBreakerOpenException(Exception):
    """Raised when circuit breaker is in OPEN state."""
    pass


class AICircuitBreaker:
    """In-memory circuit breaker with failure threshold and cooldown recovery."""

    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout_seconds: float = 30.0,
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout_seconds = recovery_timeout_seconds
        self.failure_count = 0
        self.last_failure_time: float | None = None
        self.state: str = "CLOSED"  # CLOSED, OPEN, HALF_OPEN

    def record_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"

    def record_success(self):
        self.failure_count = 0
        self.state = "CLOSED"
        self.last_failure_time = None

    def allow_request(self) -> bool:
        if self.state == "CLOSED":
            return True
        if self.state == "OPEN":
            if self.last_failure_time and (time.time() - self.last_failure_time >= self.recovery_timeout_seconds):
                self.state = "HALF_OPEN"
                return True
            return False
        if self.state == "HALF_OPEN":
            return True
        return False

    def execute_with_fallback(
        self,
        operation: Callable[[], Any],
        fallback: Callable[[], Any],
        max_retries: int = 3,
    ) -> tuple[Any, bool]:
        """Execute operation with retry; trip circuit on 3 failures and trigger fallback.

        Returns (result, used_fallback: bool).
        """
        if not self.allow_request():
            # Breaker is OPEN -> Fail fast to fallback
            return fallback(), True

        attempts = 0
        while attempts < max_retries:
            try:
                attempts += 1
                result = operation()
                self.record_success()
                return result, False
            except Exception as e:
                self.record_failure()
                if attempts >= max_retries:
                    break
                time.sleep(0.05 * (2 ** attempts))  # Exponential backoff

        # All retries exhausted -> fallback
        return fallback(), True


# Singleton instance for AI operations
ai_circuit_breaker = AICircuitBreaker()
