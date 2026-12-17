__lazy_modules__ = [
    'collections.abc',
    'pathlib',
    'viat._vault.resolver',
    'viat.providers.storage._json.config',
    'viat.support.json',
]

import json
import pathlib
from collections.abc import Callable, MutableMapping
from typing import override

from viat._vault.resolver import ViatPathResolver
from viat.exceptions import ViatAttributeStorageError, ViatMalformedStoredDataError
from viat.protocols import ViatAttributeStorage
from viat.providers.storage._mapping import MappingAttributeStorage
from viat.support.json import JsonObjectT, JsonT

from .config import JsonAttributeStorageConfig
from .connection import JsonAttributeStorageConnection


class JsonAttributeStorage(MappingAttributeStorage, ViatAttributeStorage):
    """The JSON file storage class.

    Args:
        config: All configuration required for the storage.
        resolver: A path resolver used by connections.
    """

    config: JsonAttributeStorageConfig
    """The configuration used to initialize the storage."""

    resolver: ViatPathResolver | None
    """The resolver used to initialize the storage."""

    def __init__(
        self,
        config: JsonAttributeStorageConfig,
        resolver: ViatPathResolver | None = None,
    ) -> None:
        self.config = config
        self.resolver = resolver

    @override
    def _connection_factory(
        self,
        payload: MutableMapping[str, JsonT],
        resolver: ViatPathResolver | None = None,
        validator: Callable[[JsonT], None] | None = None,
    ) -> JsonAttributeStorageConnection:
        return JsonAttributeStorageConnection(payload, resolver, validator)

    @override
    def _get_json_schema_path(self) -> pathlib.Path | None:
        return self.config.json_schema_path

    @override
    def _load_storage_data(self) -> MutableMapping[str, JsonT]:
        try:
            with self.config.storage_path.open() as file:
                return json.load(file)
        except FileNotFoundError:
            return {}
        except OSError as err:
            raise ViatAttributeStorageError('Could not read the storage file') from err
        except json.JSONDecodeError as err:
            raise ViatMalformedStoredDataError(self.config.storage_path) from err

    @override
    def _dump_storage_data(self, data: JsonObjectT) -> None:
        try:
            json_string = json.dumps(data, indent=self.config.indent)
        except json.JSONDecodeError as err:
            raise ViatAttributeStorageError('Could not serialize the stored attribute contents') from err
        finally:
            self._active_conn = None

        self.config.storage_path.write_text(json_string, encoding='utf-8')
