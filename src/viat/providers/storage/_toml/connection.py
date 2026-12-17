__lazy_modules__ = ['collections.abc', 'pathlib', 'viat.support.json']

import pathlib
from collections.abc import MutableMapping
from typing import override

from viat.providers.storage._mapping import MappingAttributeStorageConnection
from viat.support.json import JsonObjectT, JsonT

from .mutator import TomlAttributeMutator
from .reader import TomlAttributeReader


class TomlAttributeStorageConnection(MappingAttributeStorageConnection):
    """A connection class for the TOML storage."""

    @override
    def _reader_factory(self, path: pathlib.Path, json_object: JsonObjectT) -> TomlAttributeReader:
        return TomlAttributeReader(path, json_object)

    @override
    def _mutator_factory(self, path: pathlib.Path, json_object: MutableMapping[str, JsonT]) -> TomlAttributeMutator:
        return TomlAttributeMutator(path, json_object)
