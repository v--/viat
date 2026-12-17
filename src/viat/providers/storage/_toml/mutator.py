__lazy_modules__ = ['viat.support.json']

from viat.exceptions import ViatTypeError
from viat.providers.storage._mapping import MappingAttributeMutator
from viat.support.json import JsonT


class TomlAttributeMutator(MappingAttributeMutator):
    """A storage reader for TOML objects."""

    def __setitem__(self, key: str, value: JsonT) -> None:
        if value is None:
            raise ViatTypeError(self.path, 'The TOML storage does not support null values')

        super().__setitem__(key, value)
