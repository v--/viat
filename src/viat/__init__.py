"""Principal convenience module."""

from .exceptions import (
    ViatAttributeStorageError,
    ViatAttributeStorageWarning,
    ViatError,
    ViatFileTrackerError,
    ViatMalformedStoredDataError,
    ViatMissingAttributeError,
    ViatValidationError,
    ViatVaultError,
    ViatWarning,
)
from .protocols import (
    ViatAttributeMutator,
    ViatAttributeReader,
    ViatAttributeStorage,
    ViatAttributeStorageConnection,
    ViatFileTracker,
)
from .vault import ViatVault, ViatVaultStaticConfig, autoload_vault, locate_existing_vault_root


__all__ = [
    'ViatAttributeMutator',
    'ViatAttributeReader',
    'ViatAttributeStorage',
    'ViatAttributeStorageConnection',
    'ViatAttributeStorageError',
    'ViatAttributeStorageWarning',
    'ViatError',
    'ViatFileTracker',
    'ViatFileTrackerError',
    'ViatMalformedStoredDataError',
    'ViatMissingAttributeError',
    'ViatValidationError',
    'ViatVault',
    'ViatVaultError',
    'ViatVaultStaticConfig',
    'ViatWarning',
    'autoload_vault',
    'locate_existing_vault_root',
]
