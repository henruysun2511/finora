import hashlib
import json
import re
import threading
import time
from collections import OrderedDict
from typing import Any, Generic, Optional, Type, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class EngineCircuitBreaker:
    """
    Lightweight thread-safe circuit breaker per AI engine (gemini, paddle_ocr, local_stt).
    Opens after `failure_threshold` consecutive transient failures and skips the engine
    for `cooldown_seconds` to avoid cascading latency.
    """

    def __init__(
        self,
        name: str,
        failure_threshold: int = 3,
        cooldown_seconds: float = 20.0,
    ):
        self.name = name
        self.failure_threshold = max(1, failure_threshold)
        self.cooldown_seconds = max(1.0, cooldown_seconds)
        self._lock = threading.Lock()
        self._consecutive_failures = 0
        self._open_until = 0.0
        self._last_error: Optional[str] = None

    def is_open(self) -> bool:
        with self._lock:
            if self._open_until > 0.0 and time.monotonic() < self._open_until:
                return True
            if self._open_until > 0.0 and time.monotonic() >= self._open_until:
                # Half-open: reset open window to allow a probe
                self._open_until = 0.0
                self._consecutive_failures = 0
            return False

    def record_success(self) -> None:
        with self._lock:
            self._consecutive_failures = 0
            self._open_until = 0.0
            self._last_error = None

    def record_failure(self, err: Optional[Exception] = None) -> bool:
        """Records a failure and returns True if the circuit transitioned to OPEN."""
        with self._lock:
            self._consecutive_failures += 1
            self._last_error = str(err)[:200] if err else None
            if self._consecutive_failures >= self.failure_threshold:
                self._open_until = time.monotonic() + self.cooldown_seconds
                self._consecutive_failures = 0
                return True
            return False

    def reset(self) -> None:
        with self._lock:
            self._consecutive_failures = 0
            self._open_until = 0.0
            self._last_error = None

    def status(self) -> dict[str, Any]:
        with self._lock:
            now = time.monotonic()
            open_rem = max(0.0, self._open_until - now) if self._open_until > now else 0.0
            return {
                "name": self.name,
                "state": "open" if open_rem > 0 else "closed",
                "consecutive_failures": self._consecutive_failures,
                "cooldown_remaining_s": round(open_rem, 2),
                "last_error": self._last_error,
            }


class TTLCache:
    """Thread-safe in-memory LRU + TTL cache keyed by deterministic string/hash."""

    def __init__(self, max_size: int = 256, ttl_seconds: float = 120.0):
        self.max_size = max(1, max_size)
        self.ttl_seconds = max(1.0, ttl_seconds)
        self._lock = threading.Lock()
        self._store: OrderedDict[str, tuple[float, Any]] = OrderedDict()

    @staticmethod
    def hash_bytes(prefix: str, data: bytes) -> str:
        digest = hashlib.sha256(data).hexdigest()
        return f"{prefix}:{digest}"

    def get(self, key: str) -> Optional[Any]:
        now = time.monotonic()
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            expires_at, value = entry
            if now >= expires_at:
                self._store.pop(key, None)
                return None
            self._store.move_to_end(key)
            return value

    def set(self, key: str, value: Any, ttl_seconds: Optional[float] = None) -> None:
        ttl = self.ttl_seconds if ttl_seconds is None else max(1.0, ttl_seconds)
        expires_at = time.monotonic() + ttl
        with self._lock:
            self._store[key] = (expires_at, value)
            self._store.move_to_end(key)
            while len(self._store) > self.max_size:
                self._store.popitem(last=False)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


_CODE_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL | re.IGNORECASE)


def extract_json_text(raw_text: Optional[str]) -> str:
    """
    Cleans LLM output that may contain markdown code fences or stray prefix/suffix text,
    returning a valid JSON string slice.
    """
    if not raw_text or not raw_text.strip():
        raise ValueError("Empty response text from LLM")

    cleaned = raw_text.strip()

    # 1. Strip markdown ```json ... ``` fences if present
    fence_match = _CODE_FENCE_RE.search(cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    # 2. Fast path: already valid JSON
    try:
        json.loads(cleaned)
        return cleaned
    except json.JSONDecodeError:
        pass

    # 3. Extract the first balanced JSON object {...} or array [...]
    for open_ch, close_ch in (("{", "}"), ("[", "]")):
        start = cleaned.find(open_ch)
        end = cleaned.rfind(close_ch)
        if start != -1 and end > start:
            candidate = cleaned[start : end + 1]
            # Remove trailing commas before } or ]
            candidate_fixed = re.sub(r",\s*([}\]])", r"\1", candidate)
            try:
                json.loads(candidate_fixed)
                return candidate_fixed
            except json.JSONDecodeError:
                continue

    raise ValueError(f"Could not extract valid JSON from LLM response: {cleaned[:160]}")


def parse_structured_json(raw_text: Optional[str], model_cls: Type[T]) -> T:
    """
    Sanitizes raw LLM text and validates it against the given Pydantic model class.
    """
    json_str = extract_json_text(raw_text)
    return model_cls.model_validate_json(json_str)
