"""A base for the JSON and TOML [`ViatAttributeStorage`][viat.protocols.ViatAttributeStorage] providers."""

from ._mapping import (
    MappingAttributeMutator,
    MappingAttributeReader,
    MappingAttributeStorage,
    MappingAttributeStorageConnection,
)


__all__ = [
    'MappingAttributeMutator',
    'MappingAttributeReader',
    'MappingAttributeStorage',
    'MappingAttributeStorageConnection',
]
