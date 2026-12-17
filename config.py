from collections.abc import Callable
from typing import Any, TypeGuard, TypeVar
import toml
from log import log

class Config:
    def __init__(self, filename: str):
        try:
            dict = toml.load(filename)
        except FileNotFoundError:
            dict = {}

        self.discord_token = _get(dict, 'discord-token', _is_str)
        self.guild = _get(dict, 'guild', _is_str)
        self.tracker_token = _get(dict, 'tracker-token', _is_str)
        self.issues_url = _get(dict, 'issues-url', _is_str)
        self.attach_url = _get(dict, 'attachments-url', _is_str)
        self.issue_label = _get(dict, 'issue-label', _is_str)
        self.max_title = _get(dict, 'max-title-length', _is_int)
        self.begun_emoji = _get(dict, 'begun-emoji', _is_str)
        self.success_emoji = _get(dict, 'success-emoji', _is_str)
        self.success_text = _get(dict, 'success-text', _is_str)

_T = TypeVar('_T')

def _get(
    dict: dict[str, Any],
    key: str,
    predicate: Callable[[Any], TypeGuard[_T]],
) -> _T:
    descriptor = getattr(predicate, '_descriptor')
    result = dict.get(key)
    if not predicate(result):
        log.error(f'In config.toml, {key} must be set to {descriptor}.')
        exit(1)
    return result

def _descriptor(descriptor: str) -> Callable[[_T], _T]:
    def g(f: _T) -> _T:
        setattr(f, '_descriptor', descriptor)
        return f
    return g

@_descriptor('an integer')
def _is_int(value: Any) -> TypeGuard[int]:
    return isinstance(value, int)

@_descriptor('a string')
def _is_str(value: Any) -> TypeGuard[str]:
    return isinstance(value, str)
