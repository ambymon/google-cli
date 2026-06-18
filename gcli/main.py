import click
from gcli.auth import get_credentials, revoke_credentials


@click.group()
@click.option("--json", "use_json", is_flag=True, default=False, help="Output as JSON")
@click.pass_context
def cli(ctx, use_json):
    """gcli — Google services CLI."""
    ctx.ensure_object(dict)
    ctx.obj["json"] = use_json


@cli.group()
@click.pass_context
def auth(ctx):
    """Authenticate with Google."""
    pass


@auth.command("status")
@click.pass_context
def auth_status(ctx):
    """Check auth status."""
    try:
        creds = get_credentials()
        click.echo("Authenticated." if creds.valid else "Token expired.")
    except SystemExit:
        pass


@auth.command("revoke")
@click.pass_context
def auth_revoke(ctx):
    """Revoke authentication."""
    revoke_credentials()


# Import and register service groups — added as each module is built
def register_commands():
    """Register all service command groups."""
    try:
        from gcli.mail import mail
        cli.add_command(mail)
    except ImportError:
        pass
    try:
        from gcli.drive import drive
        cli.add_command(drive)
    except ImportError:
        pass
    try:
        from gcli.sheets import sheets
        cli.add_command(sheets)
    except ImportError:
        pass
    try:
        from gcli.calendar import calendar
        cli.add_command(calendar)
    except ImportError:
        pass
    try:
        from gcli.docs import docs
        cli.add_command(docs)
    except ImportError:
        pass


register_commands()
