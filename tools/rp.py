"""rp — ResourcePool CLI entry point."""
import sys
from pathlib import Path

# Make sure local tools/ is importable when run via wrapper script
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import click

from commands.new import new_cmd
from commands.log import log_cmd
from commands.find import find_cmd


@click.group(help="ResourcePool — 高质量人脉池 CLI")
def cli():
    pass


cli.add_command(new_cmd)
cli.add_command(log_cmd)
cli.add_command(find_cmd)


# These commands are added later (M2/M3/M4). Keep imports lazy so M1 alone works.
def _try_register_optional():
    try:
        from commands.due import due_cmd
        cli.add_command(due_cmd)
    except ImportError:
        pass
    try:
        from commands.suggest import suggest_cmd
        cli.add_command(suggest_cmd)
    except ImportError:
        pass
    try:
        from commands.encrypt import encrypt_cmd, decrypt_cmd
        cli.add_command(encrypt_cmd)
        cli.add_command(decrypt_cmd)
    except ImportError:
        pass


_try_register_optional()


if __name__ == "__main__":
    cli()
