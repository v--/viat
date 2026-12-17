__lazy_modules__ = ['collections.abc', 'pathlib', 'viat.support.json']

import pathlib

import dulwich.porcelain
import pytest

from viat.exceptions import ViatFileTrackerError

from .git import GitFileTracker, GitFileTrackerConfig


class TestGitFileTrackerIterPaths:
    def test_empty_repository_without_commit(self, tmp_path_safe: pathlib.Path) -> None:
        dulwich.porcelain.init(tmp_path_safe)
        tracker = GitFileTracker(GitFileTrackerConfig(tmp_path_safe))

        with pytest.raises(ViatFileTrackerError):
            set(tracker.iter_paths())

    def test_empty_commit(self, tmp_path_safe: pathlib.Path) -> None:
        repo = dulwich.porcelain.init(tmp_path_safe)
        dulwich.porcelain.commit(repo, 'test', sign=False)

        tracker = GitFileTracker(GitFileTrackerConfig(tmp_path_safe))
        assert set(tracker.iter_paths()) == set()

    def test_single_commit_with_files(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.joinpath('README.md').touch()
        tmp_path_safe.joinpath('src', 'proj').mkdir(parents=True)
        tmp_path_safe.joinpath('src', 'proj', '__init__.py').touch()

        repo = dulwich.porcelain.init(tmp_path_safe)
        dulwich.porcelain.add(repo)
        dulwich.porcelain.commit(repo, 'test', sign=False)

        tracker = GitFileTracker(GitFileTrackerConfig(tmp_path_safe))
        assert set(tracker.iter_paths()) == {
            tmp_path_safe.joinpath('README.md'),
            tmp_path_safe.joinpath('src', 'proj', '__init__.py'),
        }


class TestGitFileTrackerIsTracked:
    def test_normal_commit(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.joinpath('README.md').touch()

        repo = dulwich.porcelain.init(tmp_path_safe)
        dulwich.porcelain.add(repo)
        dulwich.porcelain.commit(repo, 'test', sign=False)

        tmp_path_safe.joinpath('CHANGELOG.md').touch()

        tracker = GitFileTracker(GitFileTrackerConfig(tmp_path_safe))
        assert tracker.is_tracked('README.md')
        assert not tracker.is_tracked('CHANGELOG.md')

    def test_directory(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.joinpath('nested').mkdir()
        tmp_path_safe.joinpath('nested', 'README.md').touch()

        repo = dulwich.porcelain.init(tmp_path_safe)
        dulwich.porcelain.add(repo)
        dulwich.porcelain.commit(repo, 'test', sign=False)

        tracker = GitFileTracker(GitFileTrackerConfig(tmp_path_safe))
        assert not tracker.is_tracked('nested')
        assert tracker.is_tracked('nested/README.md')

    def test_revision_pointer_to_old_commit(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.joinpath('README.md').touch()
        tmp_path_safe.joinpath('src', 'proj').mkdir(parents=True)
        tmp_path_safe.joinpath('src', 'proj', '__init__.py').touch()

        repo = dulwich.porcelain.init(tmp_path_safe)
        dulwich.porcelain.add(repo)
        first_commit = dulwich.porcelain.commit(repo, 'first', sign=False)

        tmp_path_safe.joinpath('README.md').unlink()
        dulwich.porcelain.add(repo)
        dulwich.porcelain.commit(repo, 'second', sign=False)

        tracker = GitFileTracker(GitFileTrackerConfig(tmp_path_safe, revision=str(first_commit)))
        assert not tracker.is_tracked('README.md')
