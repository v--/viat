__lazy_modules__ = ['pathlib']

import pathlib
from textwrap import dedent

import pytest

from viat.exceptions import ViatConfigError, ViatVaultError
from viat.vault import VIAT_SUBDIR, ViatPathResolver, ViatVault, locate_existing_vault_root


class TestVaultInitialize:
    def test_success(self, tmp_path_safe: pathlib.Path) -> None:
        vault = ViatVault.initialize(tmp_path_safe)
        assert isinstance(vault, ViatVault)

    def test_invalid_permissions(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.chmod(0o000)

        with pytest.raises(ViatVaultError):
            ViatVault.initialize(tmp_path_safe)

    def test_existing_vault(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.joinpath(VIAT_SUBDIR).mkdir()

        with pytest.raises(ViatVaultError):
            ViatVault.initialize(tmp_path_safe)


class TestVault:
    def test_missing_vault(self, tmp_path_safe: pathlib.Path) -> None:
        with pytest.raises(ViatVaultError):
            ViatVault(tmp_path_safe)

    def test_bad_permissions_on_root(self, tmp_path_safe: pathlib.Path) -> None:
        ViatVault.initialize(tmp_path_safe)
        tmp_path_safe.chmod(0o000)

        with pytest.raises(ViatVaultError):
            ViatVault(tmp_path_safe)

    def test_bad_permissions_on_viat(self, tmp_path_safe: pathlib.Path) -> None:
        ViatVault.initialize(tmp_path_safe)

        resolver = ViatPathResolver(tmp_path_safe)
        resolver.get_viat().chmod(0o000)

        with pytest.raises(ViatVaultError):
            ViatVault(tmp_path_safe)


class TestLocateExistingVaultRoot:
    def test_success(self, tmp_path_safe: pathlib.Path) -> None:
        ViatVault.initialize(tmp_path_safe)

        subdir = tmp_path_safe / 'a' / 'b'
        subdir.mkdir(parents=True)

        located_root = locate_existing_vault_root(subdir)
        assert located_root == tmp_path_safe

    def test_success_inside_viat_dir(self, tmp_path_safe: pathlib.Path) -> None:
        initial_vault = ViatVault.initialize(tmp_path_safe)
        located_root = locate_existing_vault_root(initial_vault.resolver.get_viat())
        assert located_root == tmp_path_safe

    def test_invalid(self, tmp_path_safe: pathlib.Path) -> None:
        with pytest.raises(ViatVaultError):
            locate_existing_vault_root(tmp_path_safe)


class TestVaultConfig:
    def test_unreadable_config(self, tmp_path_safe: pathlib.Path) -> None:
        ViatVault.initialize(tmp_path_safe)

        resolver = ViatPathResolver(tmp_path_safe)
        config_path = resolver.get_config('toml')
        config_path.touch()
        config_path.chmod(0o000)

        with pytest.raises(ViatConfigError):
            ViatVault(tmp_path_safe)

    def test_malformed_config(self, tmp_path_safe: pathlib.Path) -> None:
        ViatVault.initialize(tmp_path_safe)

        resolver = ViatPathResolver(tmp_path_safe)
        config_path = resolver.get_config('toml')
        config_path.write_text('gibberish')

        with pytest.raises(ViatConfigError):
            ViatVault(tmp_path_safe)

    def test_config_with_unrecognized_tracker(self, tmp_path_safe: pathlib.Path) -> None:
        ViatVault.initialize(tmp_path_safe)

        resolver = ViatPathResolver(tmp_path_safe)
        config_path = resolver.get_config('toml')
        config_path.write_text(
            dedent("""\
                [tracker]
                provider = 'unrecognized'
                """,
            ),
        )

        with pytest.raises(ViatConfigError):
            ViatVault(tmp_path_safe)

    def test_config_with_invalid_glob_tracker_pattern_type(self, tmp_path_safe: pathlib.Path) -> None:
        ViatVault.initialize(tmp_path_safe)

        resolver = ViatPathResolver(tmp_path_safe)
        config_path = resolver.get_config('toml')
        config_path.write_text(
            dedent("""\
                [tracker.glob]
                patterns = 3
                """,
            ),
        )

        with pytest.raises(ViatConfigError):
            ViatVault(tmp_path_safe)

    def test_config_with_invalid_glob_tracker_flags(self, tmp_path_safe: pathlib.Path) -> None:
        ViatVault.initialize(tmp_path_safe)

        resolver = ViatPathResolver(tmp_path_safe)
        config_path = resolver.get_config('toml')
        config_path.write_text(
            dedent("""\
                [tracker.glob]
                flags = ["INVALID"]
                """,
            ),
        )

        with pytest.raises(ViatConfigError):
            ViatVault(tmp_path_safe)
