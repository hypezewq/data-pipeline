import typer
from rich.console import Console
from rich.table import Table
from rich import box
from pathlib import Path

from pipeline.extractors.currency import fetch_rates
from pipeline.transformers.currency import enrich_rates
from pipeline.loaders.sqlite_loader import save_rates, load_history
from pipeline.loaders.csv_loader import export_csv

app = typer.Typer(
    name="data-pipeline",
    help="ETL-пайплайн: курсы валют → SQLite / CSV",
    add_completion=False,
)
console = Console()

DEFAULT_TARGETS = ["EUR", "RUB", "GBP", "CNY", "JPY", "CHF", "TRY", "KZT"]


@app.command("fetch")
def cmd_fetch(
    base: str = typer.Option("USD", "--base", "-b", help="Базовая валюта"),
    targets: str = typer.Option(
        ",".join(DEFAULT_TARGETS), "--targets", "-t",
        help="Целевые валюты через запятую: EUR,RUB,GBP"
    ),
    save: bool = typer.Option(False, "--save", "-s", help="Сохранить в SQLite"),
    csv: bool = typer.Option(False, "--csv", "-c", help="Экспорт в CSV"),
    output: Path = typer.Option(None, "--output", "-o", help="Путь для CSV"),
):
    """Fetch → Transform → Load: получить курсы и опционально сохранить."""
    target_list = [t.strip() for t in targets.split(",")]

    with console.status(f"[bold green]Получаем курсы {base.upper()} → {', '.join(target_list)}...[/bold green]"):
        try:
            raw = fetch_rates(base=base, targets=target_list)
            enriched = enrich_rates(raw)
        except Exception as e:
            console.print(f"[red]Ошибка: {e}[/red]")
            raise typer.Exit(1)

    # Таблица вывода
    table = Table(
        title=f"Курсы валют (база: {base.upper()})",
        box=box.ROUNDED, show_lines=True,
        title_style="bold green", header_style="bold",
    )
    table.add_column("Валюта", min_width=8)
    table.add_column("Название", min_width=22)
    table.add_column(f"1 {base.upper()} =", min_width=12, justify="right")
    table.add_column(f"1 X = {base.upper()}", min_width=12, justify="right")
    table.add_column("Дата", min_width=10)

    for r in enriched:
        table.add_row(r.target, r.currency_name, str(r.rate_rounded), str(r.inverse_rate), r.date)

    console.print(table)

    if save:
        n = save_rates(enriched)
        console.print(f"[green]Сохранено {n} записей в rates.db[/green]")

    if csv:
        path = export_csv(enriched, output)
        console.print(f"[green]Экспортировано в {path}[/green]")


@app.command("history")
def cmd_history(
    base: str = typer.Argument(help="Базовая валюта (напр. USD)"),
    target: str = typer.Argument(help="Целевая валюта (напр. RUB)"),
    limit: int = typer.Option(10, "--limit", "-l", help="Количество записей"),
):
    """Показать историю курса из локальной БД."""
    rows = load_history(base, target, limit)

    if not rows:
        console.print(f"[yellow]Нет данных для {base.upper()}/{target.upper()}. Сначала запусти fetch --save[/yellow]")
        return

    table = Table(
        title=f"История {base.upper()}/{target.upper()}",
        box=box.ROUNDED, show_lines=True,
        title_style="bold green", header_style="bold",
    )
    table.add_column("Дата", min_width=10)
    table.add_column("Курс", min_width=10, justify="right")
    table.add_column("Обратный", min_width=12, justify="right")
    table.add_column("Сохранено", min_width=18)

    for row in rows:
        table.add_row(row["date"], str(row["rate"]), "-", row["saved_at"])

    console.print(table)


@app.command("export")
def cmd_export(
    base: str = typer.Option("USD", "--base", "-b"),
    targets: str = typer.Option(",".join(DEFAULT_TARGETS), "--targets", "-t"),
    output: Path = typer.Option(None, "--output", "-o", help="Путь к файлу"),
):
    """Получить курсы и сразу экспортировать в CSV."""
    target_list = [t.strip() for t in targets.split(",")]

    with console.status("[bold green]Получаем данные...[/bold green]"):
        try:
            raw = fetch_rates(base=base, targets=target_list)
            enriched = enrich_rates(raw)
        except Exception as e:
            console.print(f"[red]Ошибка: {e}[/red]")
            raise typer.Exit(1)

    path = export_csv(enriched, output)
    console.print(f"[green]Сохранено {len(enriched)} записей → {path}[/green]")


if __name__ == "__main__":
    app()
