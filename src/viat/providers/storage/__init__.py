"""A convenience module that lists all [`ViatAttributeStorage`][viat.protocols.ViatAttributeStorage] providers."""

from .json import (
    JsonAttributeMutator,
    JsonAttributeReader,
    JsonAttributeStorage,
    JsonAttributeStorageConfig,
    JsonAttributeStorageConnection,
)
from .mapping import (
    MappingAttributeMutator,
    MappingAttributeReader,
    MappingAttributeStorage,
    MappingAttributeStorageConnection,
)
from .toml import (
    TomlAttributeMutator,
    TomlAttributeReader,
    TomlAttributeStorage,
    TomlAttributeStorageConfig,
    TomlAttributeStorageConnection,
)


__all__ = [
    'JsonAttributeMutator',
    'JsonAttributeReader',
    'JsonAttributeStorage',
    'JsonAttributeStorageConfig',
    'JsonAttributeStorageConnection',
    'MappingAttributeMutator',
    'MappingAttributeReader',
    'MappingAttributeStorage',
    'MappingAttributeStorageConnection',
    'TomlAttributeMutator',
    'TomlAttributeReader',
    'TomlAttributeStorage',
    'TomlAttributeStorageConfig',
    'TomlAttributeStorageConnection',
]
