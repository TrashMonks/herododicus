from collections.abc import Callable
from typing import Any, TypeGuard, TypeVar, cast
import toml
from log import log

class Config:
    def __init__(self, filename: str):
        try:
            dict = toml.load(filename)
        except FileNotFoundError:
            dict = {}

        self.discord_token = _get(dict, 'discord-token', _is_str, 'a string')
        self.guild = _get(dict, 'guild', _is_str, 'a string')
        self.roles = _get(dict, 'roles', _is_str_list, 'a list of strings')
        self.tracker_token = _get(dict, 'tracker-token', _is_str, 'a string')
        self.issues_url = _get(dict, 'issues-url', _is_str, 'a string')
        self.attach_url = _get(dict, 'attachments-url', _is_str, 'a string')
        self.issue_label = _get(dict, 'issue-label', _is_str, 'a string')
        self.max_title = _get(dict, 'max-title-length', _is_int, 'an integer')
        self.begun_emoji = _get(dict, 'begun-emoji', _is_str, 'a string')
        self.success_emoji = _get(dict, 'success-emoji', _is_str, 'a string')
        self.success_text = _get(dict, 'success-text', _is_str, 'a string')

T = TypeVar('T')

def _get(
    dict: dict[str, Any],
    key: str,
    predicate: Callable[[Any], TypeGuard[T]],
    descriptor: str,
) -> T:
    result = dict.get(key)
    if not predicate(result):
        log.error(f'In config.toml, {key} must be set to {descriptor}.')
        exit(1)
    return result

def _is_int(value: Any) -> TypeGuard[int]:
    return isinstance(value, int)

def _is_str(value: Any) -> TypeGuard[str]:
    return isinstance(value, str)

def _is_str_list(value: Any) -> TypeGuard[list[str]]:
    return (isinstance(value, list) and
            all(isinstance(element, str)
                for element in cast(list[Any], value)))
