"""mesh-health entry point."""

from __future__ import annotations

import sys
import time

import typer
from rich.console import Console
from rich.table import Table

from .checks import build_checks
from .prom import PromClient, PromError

app = typer.Typer(
    add_completion=False,
    help="Run a handful of PromQL checks against a Prometheus and exit non-zero on breach.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def check(
    prom: str = typer.Option(
        ..., "--prom", help="Prometheus base URL (e.g. http://localhost:9090)."
    ),
    slo: float = typer.Option(0.995, "--slo", min=0.0, max=1.0, help="Target availability SLO."),
    namespace: str = typer.Option("demo", "--namespace", "-n", help="Workload namespace."),
    window: str = typer.Option("5m", "--window", help="PromQL window (e.g. 5m, 1h)."),
    timeout: int = typer.Option(
        0, "--timeout", min=0, help="Seconds to keep retrying until all checks pass. 0 = no retry."
    ),
    poll_interval: int = typer.Option(10, "--poll", min=1, help="Retry interval in seconds."),
) -> None:
    """Run the built-in checks once (or until --timeout)."""
    client = PromClient(base_url=prom)
    checks = build_checks(namespace=namespace, slo=slo, window=window)

    deadline = time.monotonic() + timeout
    attempt = 0

    while True:
        attempt += 1
        ok, results = _run_once(client, checks)
        _render(results, attempt=attempt)

        if ok:
            console.print("\n[bold green]All checks passed.[/bold green]")
            raise typer.Exit(code=0)

        any_unreachable = any(r.get("error") for r in results)
        if any_unreachable and timeout == 0:
            raise typer.Exit(code=2)

        if time.monotonic() >= deadline:
            raise typer.Exit(code=2 if any_unreachable else 1)

        console.print(f"[yellow]waiting {poll_interval}s before retry...[/yellow]")
        time.sleep(poll_interval)


def _run_once(client: PromClient, checks) -> tuple[bool, list[dict]]:
    results: list[dict] = []
    all_ok = True
    for c in checks:
        ok, value, err = c.run(client)
        all_ok = all_ok and ok
        results.append(
            {
                "name": c.name,
                "ok": ok,
                "value": value,
                "error": err,
                "fail": c.fail_message,
            }
        )
    return all_ok, results


def _render(results: list[dict], attempt: int) -> None:
    table = Table(title=f"mesh-health — attempt {attempt}", show_lines=False)
    table.add_column("check")
    table.add_column("value", justify="right")
    table.add_column("status")
    for r in results:
        status = "[green]PASS[/green]" if r["ok"] else "[red]FAIL[/red]"
        value = f"{r['value']:.4g}" if r["error"] is None else r["error"]
        name = r["name"] if r["ok"] else f"{r['name']} — {r['fail']}"
        table.add_row(name, value, status)
    console.print(table)


def main() -> None:
    try:
        app()
    except PromError as exc:
        console.print(f"[red]prometheus error:[/red] {exc}")
        sys.exit(2)


if __name__ == "__main__":
    main()
