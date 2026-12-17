import pathlib

import click

from viat.vault import ViatVault, resolve_enforced_vault_path

from .group import viat


@viat.command()
@click.pass_context
def init(ctx: click.Context) -> None:
    """Initialize a new vault."""
    vault_path = resolve_enforced_vault_path() or pathlib.Path.cwd()
    ViatVault.initialize(vault_path, ctx.obj.vault_config)
