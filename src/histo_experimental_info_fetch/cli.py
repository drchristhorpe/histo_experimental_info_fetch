"""Click CLI for histo-experimental-info-fetch."""

from __future__ import annotations

import json
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from histo_experimental_info_fetch.core import ExperimentalInfoFetcher
from histo_experimental_info_fetch.http import DEFAULT_CACHE_DIR

console = Console()


@click.command()
@click.argument("pdb_ids", nargs=-1, required=True)
@click.option("--output", "-o", type=click.Path(file_okay=False, dir_okay=True), default=None,
              help="Optional output dir; writes {pdb_id}.json per entry.")
@click.option("--cache-dir", type=click.Path(file_okay=False, dir_okay=True, path_type=Path),
              default=None, help="HTTP cache dir (default: ~/.cache/histo_experimental_info_fetch).")
@click.option("--refresh", is_flag=True, help="Bypass cache and re-fetch.")
@click.option("--json", "as_json", is_flag=True, help="Print the raw result JSON instead of a table.")
def main(pdb_ids: tuple[str, ...], output: str | None, cache_dir: Path | None,
         refresh: bool, as_json: bool) -> None:
    """Fetch normalised experimental info (method, resolution, cell) from PDBe.

    For each PDB_ID, fetches the PDBe experiment record and normalises it to
    experimental_method / resolution / (spacegroup, cell for X-ray).

    Example:
        histo-experimental-info-fetch 1ao7 6zp5 2k9j
    """
    fetcher = ExperimentalInfoFetcher(cache_dir=cache_dir, refresh=refresh)
    result = fetcher.run(list(pdb_ids), output)

    if as_json:
        console.print_json(json.dumps(result))
        return

    table = Table(title="PDBe experimental info")
    table.add_column("PDB ID", style="cyan")
    table.add_column("Method", style="magenta")
    table.add_column("Resolution (Å)", style="green")
    table.add_column("Spacegroup", style="yellow")
    for res in result["results"]:
        if res["found"]:
            info = res["experimental_info"]
            resn = info.get("resolution")
            table.add_row(res["pdb_id"], info.get("experimental_method", ""),
                          "—" if resn is None else f"{resn}",
                          info.get("spacegroup", "") or "—")
        else:
            table.add_row(res["pdb_id"], "[red]not found[/red]", "—", "—")
    console.print(table)
    console.print(f"[bold]Total:[/bold] {result['total_found']}/{result['total_pdbs']} found"
                  + (f", written to [cyan]{output}[/cyan]" if output else ""))
    console.print(f"[dim]Cache:[/dim] {cache_dir or DEFAULT_CACHE_DIR}")


if __name__ == "__main__":
    main()
