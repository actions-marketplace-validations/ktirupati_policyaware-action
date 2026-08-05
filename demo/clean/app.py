"""Minimal project fixture with no credentials or direct model calls."""


def normalize_request(value: str) -> str:
    return value.strip()
