"""Tools for tracking which files are known to viat."""

__lazy_modules__ = [
    'collections.abc',
    'pathlib',
    'viat._vault.resolver',
    'viat.providers.tracker._git.config',
]

import pathlib
from collections.abc import Iterable
from typing import TYPE_CHECKING, override

import dulwich.objects
import dulwich.porcelain
import dulwich.repo

from viat._vault.config import ViatVaultStaticConfig
from viat._vault.resolver import ViatPathResolver
from viat.exceptions import ViatFileTrackerError
from viat.protocols import ViatFileTracker
from viat.providers.tracker._base_mixin import TrackerBaseMixin

from .config import GitFileTrackerConfig


class GitFileTracker(TrackerBaseMixin, ViatFileTracker):
    """The git file tracker.

    Args:
        config: All configuration required for the tracker.
        resolver: A path resolver used to process incoming paths.
        static_config: Static configuration for the vault.
    """

    config: GitFileTrackerConfig
    """The configuration used to initialize the tracker."""

    resolver: ViatPathResolver | None
    """The resolver used to initialize the storage."""

    static_config: ViatVaultStaticConfig
    """The vault's static configuration."""

    _repo: dulwich.repo.Repo

    def __init__(
        self,
        config: GitFileTrackerConfig,
        resolver: ViatPathResolver | None = None,
        static_config: ViatVaultStaticConfig | None = None,
    ) -> None:
        try:
            self._repo = dulwich.repo.Repo(config.repo_root.as_posix())
        except Exception as err:
            raise ViatFileTrackerError('The tracker root is not a git repository') from err

        self.config = config
        self.resolver = resolver
        self.static_config = static_config or ViatVaultStaticConfig()

    def _recurse_into_tree(self, tree: dulwich.objects.Tree, base_path: pathlib.Path) -> Iterable[pathlib.Path]:
        for tree_entry in tree.iteritems():
            obj = self._repo[tree_entry.sha]
            entry_path = tree_entry.path.decode('utf-8')

            match obj:
                case dulwich.objects.Blob():
                    yield base_path / entry_path

                case dulwich.objects.Tree():
                    yield from self._recurse_into_tree(obj, base_path / entry_path)

    @override
    def iter_paths(self) -> Iterable[pathlib.Path]:
        try:
            ref = self._repo[self.config.revision.encode('utf-8')]
        except KeyError:
            raise ViatFileTrackerError('No git HEAD pointer') from None

        if not isinstance(ref, dulwich.objects.Commit):
            raise ViatFileTrackerError('git HEAD does not point to a commit')

        tree = self._repo[ref.tree]

        if TYPE_CHECKING:
            assert isinstance(tree, dulwich.objects.Tree)

        yield from self._recurse_into_tree(tree, self.config.repo_root)

    @override
    def is_tracked(self, path: pathlib.Path | str) -> bool:
        rel_path = self._resolve_path(path)

        try:
            obj = dulwich.porcelain.get_object_by_path(self._repo, rel_path.as_posix())
            # Only mark files as tracked
            return isinstance(obj, dulwich.objects.Blob)
        except KeyError:
            return False
