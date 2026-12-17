__lazy_modules__ = ['viat.support.json']

import json
import pathlib

import click

from viat._cli.output import print_json_value
from viat.exceptions import ViatCliError
from viat.support.json import JsonT  # ruff: ignore[typing-only-first-party-import]
from viat.vault import autoload_vault

from .group import viat


@viat.command('set')
@click.option('-r', '--raw', is_flag=True, help='Treat the value like a string rather than as JSON.')
@click.argument('path', type=pathlib.Path)
@click.argument('attr', type=str)
@click.argument('value', type=str)
@click.pass_context
def set_(ctx: click.Context, path: pathlib.Path, attr: str, value: str, raw: bool) -> None:
    """Update a stored attribute for a tracked file.

    Unless the --raw parameter is given, we treat the value as JSON.
    """
    parsed_value: JsonT

    if raw:
        parsed_value = value
    else:
        try:
            parsed_value = json.loads(value)
        except json.JSONDecodeError as err:
            raise ViatCliError(f'Malformed JSON string {value!r}') from err

    vault = autoload_vault(ctx.obj.vault_config)
    vault.tracker.validate_tracked(path)

    with vault.storage as conn, conn.get_mutator(path) as mut:
        mut[attr] = parsed_value
        updated = dict(mut)

    print_json_value(updated)
