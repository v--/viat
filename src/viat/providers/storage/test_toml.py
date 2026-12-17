__lazy_modules__ = ['collections.abc', 'pathlib', 'viat.support.json']

import pathlib
from textwrap import dedent

import pytest

from viat.exceptions import (
    ViatAttributeStorageError,
    ViatMalformedStoredDataError,
    ViatStoredDataValidationWarning,
    ViatValidationError,
)

from .toml import TomlAttributeStorage, TomlAttributeStorageConfig


class TestTomlStorage:
    def test_no_storage_file(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        with storage as conn, conn.get_mutator('table') as mut:
            mut['key'] = 'value'

        expected_contents = dedent("""\
            [table]
            key = "value"
            """,
        )

        assert storage_path.read_text() == expected_contents

    def test_no_storage_file_failed_creation(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.chmod(0o000)
        storage_path = tmp_path_safe.joinpath('storage.toml')
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        # ruff: ignore[multiple-with-statements]
        with pytest.raises(ViatAttributeStorageError):
            with storage as _conn:
                ...

    def test_basic_mutation(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        with storage as conn, conn.get_mutator('table') as mut:
            mut['key'] = 'value'

        expected_contents = dedent("""\
            [table]
            key = "value"
            """,
        )

        assert storage_path.read_text() == expected_contents

    def test_comment_preservation(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        initial_contents = dedent("""\
            # Comment
            [table]
            key = "value"
            """,
        )

        storage_path.write_text(initial_contents)
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        with storage as conn, conn.get_mutator('table') as mut:
            mut['key'] = 'new_value'

        expected_contents = dedent("""\
            # Comment
            [table]
            key = "new_value"
            """,
        )

        assert storage_path.read_text() == expected_contents

    def test_inline_comment_preservation(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        initial_contents = dedent("""\
            [table]
            key = "value"  # Comment
            """,
        )

        storage_path.write_text(initial_contents)
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        with storage as conn, conn.get_mutator('table') as mut:
            mut['key'] = 'new_value'

        expected_contents = dedent("""\
            [table]
            key = "new_value"  # Comment
            """,
        )

        assert storage_path.read_text() == expected_contents

    def test_automatic_table_removal(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        initial_contents = dedent("""\
            [table]
            key = "value"
            """,
        )

        storage_path.write_text(initial_contents)
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        with storage as conn, conn.get_mutator('table') as mut:
            del mut['key']

        assert storage_path.read_text() == ''

    def test_no_key_sorting(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        initial_contents = dedent("""\
            [table2]
            key2 = "value2"
            key1 = "value1"

            [table1]
            key1 = "value1"
            key2 = "value2"
            """,
        )

        storage_path.write_text(initial_contents)
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        with storage as _conn:
            ...

        assert storage_path.read_text() == initial_contents

    def test_not_saving_without_mutation(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        storage_path.touch()
        expected_mod_time = storage_path.stat().st_mtime
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        with storage as conn, conn.get_reader('test') as _reader:
            ...

        actual_mod_time = storage_path.stat().st_mtime
        assert actual_mod_time == expected_mod_time

    def test_inaccessible_config(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        storage_path.touch()
        storage_path.chmod(0o000)
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        # ruff: ignore[multiple-with-statements]
        with pytest.raises(ViatAttributeStorageError):
            with storage as _conn:
                ...

    def test_malformed_config(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        storage_path.write_text('gibberish')
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        # ruff: ignore[multiple-with-statements]
        with pytest.raises(ViatMalformedStoredDataError):
            with storage as _conn:
                ...

    def test_failed_validation_for_stored_data(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        initial_contents = dedent("""\
            [table]
            key = "value"
            """,
        )

        storage_path.write_text(initial_contents)

        schema_path = tmp_path_safe.joinpath('schema.json')
        schema_path.write_text(
            dedent("""\
                {
                    "type": "object",
                    "properties": {
                        "key": {
                            "type": "number"
                        }
                    }
                }""",
            ),
        )

        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path, schema_path))

        # ruff: ignore[multiple-with-statements]
        with pytest.warns(ViatStoredDataValidationWarning):
            with storage as _conn:
                ...

    def test_update_failing_validation(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        initial_contents = dedent("""\
            [table]
            key = "value"
            """,
        )

        storage_path.write_text(initial_contents)
        expected_mod_time = storage_path.stat().st_mtime

        schema_path = tmp_path_safe.joinpath('schema.json')
        schema_path.write_text(
            dedent("""\
                {
                    "type": "object",
                    "properties": {
                        "key": {
                            "type": "string"
                        }
                    }
                }""",
            ),
        )

        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path, schema_path))

        with pytest.raises(ViatValidationError):  # ruff: ignore[multiple-with-statements]
            with storage as conn, conn.get_mutator('table') as mut:
                mut['key'] = 3

        actual_mod_time = storage_path.stat().st_mtime
        assert actual_mod_time == expected_mod_time

    def test_update_with_null(self, tmp_path_safe: pathlib.Path) -> None:
        storage_path = tmp_path_safe.joinpath('storage.toml')
        storage_path.touch()
        storage = TomlAttributeStorage(TomlAttributeStorageConfig(storage_path))

        # ruff: ignore[multiple-with-statements]
        with pytest.raises(ViatAttributeStorageError):
            with storage as conn, conn.get_mutator('table') as mut:
                mut['key'] = None
