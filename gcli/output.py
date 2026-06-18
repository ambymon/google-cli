import json
import click


def format_output(data, columns, use_json=False):
    """Format data as JSON or human-readable table.

    Args:
        data: list of dicts
        columns: list of (key, header, width) tuples
        use_json: if True, output JSON
    """
    if use_json:
        click.echo(json.dumps(data, ensure_ascii=False, indent=2))
        return

    if not data:
        click.echo("No results.")
        return

    # Print header
    header = "  ".join(h.ljust(w) for _, h, w in columns)
    click.echo(header)
    click.echo("-" * len(header))

    # Print rows
    for item in data:
        row = "  ".join(str(item.get(k, "")).ljust(w)[:w] for k, _, w in columns)
        click.echo(row)


def format_single(data, use_json=False):
    """Format a single item as JSON or readable text."""
    if use_json:
        click.echo(json.dumps(data, ensure_ascii=False, indent=2))
        return
    for key, value in data.items():
        click.echo(f"{key}: {value}")


def confirm_delete(item_description):
    """Ask user to confirm deletion. Returns True if confirmed."""
    return click.confirm(f"Are you sure you want to delete {item_description}?", default=False)
