import click
from parquet_term.parquet_term import ParquetViewer


@click.command()
@click.option('--path', type=str, help='Path to the file to be processed.')
def cli(path):
    """CLI for inspecting Parquet files"""
    if not path:
        click.echo("Please provide a valid file path.")
        return

    ParquetViewer(path).run()
