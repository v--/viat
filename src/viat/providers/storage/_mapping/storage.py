__lazy_modules__ = [
    'collections.abc',
    'pathlib',
    'types',
    'viat._vault.resolver',
    'viat.providers.storage._mapping.connection',
    'viat.support.json',
]

import json
import pathlib
from collections.abc import Callable, MutableMapping
from types import TracebackType
from typing import override

import fastjsonschema

from viat._vault.resolver import ViatPathResolver
from viat.exceptions import ViatAttributeStorageError
from viat.protocols import ViatAttributeStorage
from viat.support.json import JsonObjectT, JsonT

from .connection import MappingAttributeStorageConnection


class MappingAttributeStorage(ViatAttributeStorage):
    """A generic file storage class."""
    _active_conn: MappingAttributeStorageConnection | None = None
    resolver: ViatPathResolver | None

    def _get_json_schema_path(self) -> pathlib.Path | None:
        raise NotImplementedError

    def _load_storage_data(self) -> MutableMapping[str, JsonT]:
        raise NotImplementedError

    def _dump_storage_data(self, data: JsonObjectT) -> None:
        raise NotImplementedError

    def _connection_factory(
        self,
        payload: MutableMapping[str, JsonT],
        resolver: ViatPathResolver | None = None,
        validator: Callable[[JsonT], None] | None = None,
    ) -> MappingAttributeStorageConnection:
        raise NotImplementedError

    @override
    def __enter__(self) -> MappingAttributeStorageConnection:
        if self._active_conn:
            raise ViatAttributeStorageError('This storage already has an active connection')

        storage_payload = self._load_storage_data()

        if json_schema_path := self._get_json_schema_path():
            try:
                with json_schema_path.open() as file:
                    schema_content = json.load(file)
                    validator = fastjsonschema.compile(schema_content)
            except OSError as err:
                raise ViatAttributeStorageError('Could not read the schema file') from err
            except json.JSONDecodeError as err:
                raise ViatAttributeStorageError('Could not decode the schema file') from err
            except fastjsonschema.JsonSchemaDefinitionException as err:
                raise ViatAttributeStorageError('Invalid schema file') from err
        else:
            validator = None

        self._active_conn = self._connection_factory(storage_payload, self.resolver, validator)
        return self._active_conn

    @override
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
     ) -> None:
        if not self._active_conn:
            raise ViatAttributeStorageError('This storage has no active connection')

        if exc_value or not self._active_conn.has_mutations:
            self._active_conn = None
            return

        self._dump_storage_data(self._active_conn.payload)
