__lazy_modules__ = ['collections.abc', 'pathlib', 'viat.support.json']

import pathlib

from .glob import GlobFileTracker, GlobFileTrackerConfig


class TestGlobFileTrackerIterPaths:
    def test_no_patterns(self, tmp_path_safe: pathlib.Path) -> None:
        tracker = GlobFileTracker(GlobFileTrackerConfig(tmp_path_safe, patterns=[]))
        assert set(tracker.iter_paths()) == set()

    def test_fixed_file_pattern(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.joinpath('README.md').touch()
        tracker = GlobFileTracker(GlobFileTrackerConfig(tmp_path_safe, patterns=['README.md']))
        assert set(tracker.iter_paths()) == {pathlib.Path('README.md')}

    def test_absolute_fixed_file_pattern(self, tmp_path_safe: pathlib.Path) -> None:
        readme = tmp_path_safe.joinpath('README.md')
        readme.touch()
        subdir = tmp_path_safe.joinpath('subdir')
        subdir.mkdir()

        tracker = GlobFileTracker(GlobFileTrackerConfig(subdir, patterns=[readme.as_posix()]))
        assert set(tracker.iter_paths()) == {readme}

    def test_wildcard_pattern(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.joinpath('a').mkdir()
        tmp_path_safe.joinpath('a', 'b').touch()
        tracker = GlobFileTracker(GlobFileTrackerConfig(tmp_path_safe, patterns=['*/b']))
        assert set(tracker.iter_paths()) == {pathlib.Path('a/b')}

    def test_nested_wildcard_pattern(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.joinpath('a').mkdir()
        tmp_path_safe.joinpath('a', 'b').touch()
        tracker = GlobFileTracker(GlobFileTrackerConfig(tmp_path_safe, patterns=['*/b']))
        assert set(tracker.iter_paths()) == {pathlib.Path('a/b')}

    def test_doubly_nested_wildcard_pattern(self, tmp_path_safe: pathlib.Path) -> None:
        tmp_path_safe.joinpath('a', 'b').mkdir(parents=True)
        tmp_path_safe.joinpath('a', 'b', 'c').touch()

        shallow_tracker = GlobFileTracker(GlobFileTrackerConfig(tmp_path_safe, patterns=['*/c']))
        assert set(shallow_tracker.iter_paths()) == set()

        nested_tracker = GlobFileTracker(GlobFileTrackerConfig(tmp_path_safe, patterns=['**/c']))
        assert set(nested_tracker.iter_paths()) == {pathlib.Path('a/b/c')}
