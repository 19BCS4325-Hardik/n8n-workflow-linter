"""Reads the optional settings file."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from n8n_linter.issue import SEVERITIES
from n8n_linter.rules import RULES

FILE_NAME = ".n8nlint.json"


class SettingsError(ValueError):
    """The settings file can't be used."""


@dataclass(frozen=True)
class Settings:
    ignore: tuple[str, ...] = ()
    severity: dict[str, str] = field(default_factory=dict)  # rule name to its new severity

    @classmethod
    def from_dict(cls, data: Any) -> Settings:
        """Rejects anything it doesn't know, because a typo would otherwise do nothing silently."""
        if not isinstance(data, dict):
            raise SettingsError("expected a JSON object")
        for key in data:
            if key not in ("ignore", "severity"):
                raise SettingsError(f'unknown setting "{key}" (choose from ignore, severity)')
        return cls(_read_ignore(data.get("ignore", [])), _read_severity(data.get("severity", {})))


def _read_ignore(raw: Any) -> tuple[str, ...]:
    if not isinstance(raw, list) or not all(isinstance(name, str) for name in raw):
        raise SettingsError('"ignore" must be a list of rule names')
    _check_names(raw)
    return tuple(raw)


def _read_severity(raw: Any) -> dict[str, str]:
    if not isinstance(raw, dict):
        raise SettingsError('"severity" must be an object with rule names as keys')
    _check_names(raw)
    for name, severity in raw.items():
        if severity not in SEVERITIES:
            raise SettingsError(f'the severity of "{name}" must be "error" or "warning"')
    return raw


def _check_names(names: list[str] | dict[str, Any]) -> None:
    for name in names:
        if name not in RULES:
            raise SettingsError(f'unknown rule "{name}"')


def load_settings(folder: Path) -> Settings:
    """The settings in this folder, or the defaults if it has no settings file."""
    path = folder / FILE_NAME
    try:
        return Settings.from_dict(json.loads(path.read_text(encoding="utf-8")))
    except FileNotFoundError:
        return Settings()
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise SettingsError(f"{path}: not valid JSON: {error}") from error
    except (OSError, SettingsError) as error:
        raise SettingsError(f"{path}: {error}") from error
