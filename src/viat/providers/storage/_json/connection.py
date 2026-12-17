__lazy_modules__ = ['collections.abc', 'pathlib', 'viat.support.json']

import pathlib
from collections.abc import MutableMapping
from typing import override

from viat.providers.storage._mapping import MappingAttributeStorageConnection
from viat.support.json import JsonObjectT, JsonT

from .mutator import JsonAttributeMutator
from .reader import JsonAttributeReader


class JsonAttributeStorageConnection(MappingAttributeStorageConnection):
    """A connection class for the JSON storage."""

    @override
    def _reader_factory(self, path: pathlib.Path, json_object: JsonObjectT) -> JsonAttributeReader:
        return JsonAttributeReader(path, json_object)

    @override
    def _mutator_factory(self, path: pathlib.Path, json_object: MutableMapping[str, JsonT]) -> JsonAttributeMutator:
        return JsonAttributeMutator(path, json_object)
