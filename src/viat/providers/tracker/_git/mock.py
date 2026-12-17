__lazy_modules__ = [
    'viat._vault.resolver',
    'viat.providers.tracker._git.config',
]

from viat._vault.resolver import ViatPathResolver
from viat.exceptions import ViatIntegrityError
from viat.protocols import ViatFileTracker

from .config import GitFileTrackerConfig


class GitFileTracker(ViatFileTracker):
    """A mock git file tracker implementation that raises an error on init.

    Raises:
        viat.exceptions.ViatIntegrityError: Always
    """

    # ruff: ignore[unused-method-parameter]
    def __init__(self, config: GitFileTrackerConfig, resolver: ViatPathResolver) -> None:
        raise ViatIntegrityError('dulwich is required for the git file tracker')
