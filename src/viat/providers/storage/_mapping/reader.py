__lazy_modules__ = ['pathlib']

import pathlib
from collections.abc import Iterator, Mapping

from viat.exceptions import ViatMissingAttributeError
from viat.protocols import ViatAttributeReader
from viat.support.json import JsonT


class MappingAttributeReader(ViatAttributeReader, Mapping[str, JsonT]):
    """A generic storage reader.

    Args:
        path: The path to which the table corresponds.
        json_object: The object to proxy.
    """

    path: pathlib.Path
    """The path used to initialize the reader."""

    json_object: Mapping[str, JsonT]
    """The object used to initialize the reader."""

    def __init__(self, path: pathlib.Path, json_object: Mapping[str, JsonT]) -> None:
        self.path = path
        self.json_object = json_object

    def __getitem__(self, key: str) -> JsonT:
        try:
            return self.json_object[key]
        except KeyError:
            raise ViatMissingAttributeError(self.path, key) from None

    def __iter__(self) -> Iterator[str]:
        return iter(self.json_object)

    def __len__(self) -> int:
        return len(self.json_object)
