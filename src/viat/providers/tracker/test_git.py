import pathlib

import dulwich.porcelain
import pytest

from viat.exceptions import ViatFileTrackerError

from .git import GitFileTracker, GitFileTrackerConfig


class TestGitFileTrackerIterPaths:
    def test_empty_repository_without_commit(self, temp_directory: pathlib.Path) -> None:
        dulwich.porcelain.init(temp_directory)
        tracker = GitFileTracker(GitFileTrackerConfig(temp_directory))

        with pytest.raises(ViatFileTrackerError):
            set(tracker.iter_paths())

    def test_empty_commit(self, temp_directory: pathlib.Path) -> None:
        repo = dulwich.porcelain.init(temp_directory)
        dulwich.porcelain.commit(repo, 'test', sign=False)

        tracker = GitFileTracker(GitFileTrackerConfig(temp_directory))
        assert set(tracker.iter_paths()) == set()

    def test_single_commit_with_files(self, temp_directory: pathlib.Path) -> None:
        temp_directory.joinpath('README.md').touch()
        temp_directory.joinpath('src', 'proj').mkdir(parents=True)
        temp_directory.joinpath('src', 'proj', '__init__.py').touch()

        repo = dulwich.porcelain.init(temp_directory)
        dulwich.porcelain.add(repo)
        dulwich.porcelain.commit(repo, 'test', sign=False)

        tracker = GitFileTracker(GitFileTrackerConfig(temp_directory))
        assert set(tracker.iter_paths()) == {
            temp_directory.joinpath('README.md'),
            temp_directory.joinpath('src', 'proj', '__init__.py'),
        }


class TestGitFileTrackerIsTracked:
    def test_normal_commit(self, temp_directory: pathlib.Path) -> None:
        temp_directory.joinpath('README.md').touch()

        repo = dulwich.porcelain.init(temp_directory)
        dulwich.porcelain.add(repo)
        dulwich.porcelain.commit(repo, 'test', sign=False)

        temp_directory.joinpath('CHANGELOG.md').touch()

        tracker = GitFileTracker(GitFileTrackerConfig(temp_directory))
        assert tracker.is_tracked('README.md')
        assert not tracker.is_tracked('CHANGELOG.md')

    def test_directory(self, temp_directory: pathlib.Path) -> None:
        temp_directory.joinpath('nested').mkdir()
        temp_directory.joinpath('nested', 'README.md').touch()

        repo = dulwich.porcelain.init(temp_directory)
        dulwich.porcelain.add(repo)
        dulwich.porcelain.commit(repo, 'test', sign=False)

        tracker = GitFileTracker(GitFileTrackerConfig(temp_directory))
        assert not tracker.is_tracked('nested')
        assert tracker.is_tracked('nested/README.md')

    def test_revision_pointer_to_old_commit(self, temp_directory: pathlib.Path) -> None:
        temp_directory.joinpath('README.md').touch()
        temp_directory.joinpath('src', 'proj').mkdir(parents=True)
        temp_directory.joinpath('src', 'proj', '__init__.py').touch()

        repo = dulwich.porcelain.init(temp_directory)
        dulwich.porcelain.add(repo)
        first_commit = dulwich.porcelain.commit(repo, 'first', sign=False)

        temp_directory.joinpath('README.md').unlink()
        dulwich.porcelain.add(repo)
        dulwich.porcelain.commit(repo, 'second', sign=False)

        tracker = GitFileTracker(GitFileTrackerConfig(temp_directory, revision=str(first_commit)))
        assert not tracker.is_tracked('README.md')
