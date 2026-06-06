import argparse
import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich import box

from pipeline.extractors.currency import fetch_rates
from pipeline.transformers.currency import enrich_rates
from pipeline.loaders.sqlite_loader import save_rates, load_history
from pipeline.loaders.csv_loader import export_csv

console = Console()
DEFAULT_TARGETS = "EUR,RUB,GBP,CNY,JPY,CHF,TRY,KZT"


def cmd_fetch(args):
    target_list = [t.strip() for t in args.targets.split(",")]

    with console.status(f"[bold green]Получаем курсы {args.base.upper()}...[/bold green]"):
        try:
            raw = fetch_rates(base=args.base, targets=target_list)
            enriched = enrich_rates(raw)
        except Exception as e:
            console.print(f"[red]Ошибка: {e}[/red]")
            sys.exit(1)

    table = Table(
        title=f"Курсы валют (база: {args.base.upper()})",
        box=box.ROUNDED, show_lines=True,
        title_style="bold green", header_style="bold",
    )
    table.add_column("Валюта", min_width=8)
    table.add_column("Название", min_width=22)
    table.add_column(f"1 {args.base.upper()} =", min_width=12, justify="right")
    table.add_column(f"1 X = {args.base.upper()}", min_width=12, justify="right")
    table.add_column("Дата", min_width=10)

    for r in enriched:
        table.add_row(r.target, r.currency_name, str(r.rate_rounded), str(r.inverse_rate), r.date)

    console.print(table)

    if args.save:
        n = save_rates(enriched)
        console.print(f"[green]Сохранено {n} записей в rates.db[/green]")

    if args.csv:
        path = export_csv(enriched, Path(args.output) if args.output else None)
        console.print(f"[green]Экспортировано в {path}[/green]")


def cmd_history(args):
    if "/" not in args.pair:
        console.print("[red]Формат: USD/RUB (базовая/целевая)[/red]")
        sys.exit(1)

    base, target = args.pair.upper().split("/", 1)
    rows = load_history(base, target, args.limit)

    if not rows:
        console.print(f"[yellow]Нет данных для {base}/{target}. Сначала запусти: python main.py fetch --save[/yellow]")
        return

    table = Table(
        title=f"История {base}/{target}",
        box=box.ROUNDED, show_lines=True,
        title_style="bold green", header_style="bold",
    )
    table.add_column("Дата", min_width=10)
    table.add_column("Курс", min_width=10, justify="right")
    table.add_column("Сохранено", min_width=18)

    for row in rows:
        table.add_row(row["date"], str(row["rate"]), row["saved_at"])

    console.print(table)


def cmd_export(args):
    target_list = [t.strip() for t in args.targets.split(",")]

    with console.status("[bold green]Получаем данные...[/bold green]"):
        try:
            raw = fetch_rates(base=args.base, targets=target_list)
            enriched = enrich_rates(raw)
        except Exception as e:
            console.print(f"[red]Ошибка: {e}[/red]")
            sys.exit(1)

    path = export_csv(enriched, Path(args.output) if args.output else None)
    console.print(f"[green]Сохранено {len(enriched)} записей → {path}[/green]")


def main():
    parser = argparse.ArgumentParser(
        prog="data-pipeline",
        description="ETL-пайплайн: курсы валют → SQLite / CSV",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # ── fetch ──────────────────────────────────────────────────────────────────
    p_fetch = sub.add_parser("fetch", help="Получить курсы валют")
    p_fetch.add_argument("--base", "-b", default="USD", help="Базовая валюта (по умолчанию: USD)")
    p_fetch.add_argument("--targets", "-t", default=DEFAULT_TARGETS, help="Валюты через запятую")
    p_fetch.add_argument("--save", "-s", action="store_true", help="Сохранить в SQLite")
    p_fetch.add_argument("--csv", "-c", action="store_true", help="Экспорт в CSV")
    p_fetch.add_argument("--output", "-o", default=None, help="Путь для CSV файла")
    p_fetch.set_defaults(func=cmd_fetch)

    # ── history ────────────────────────────────────────────────────────────────
    p_hist = sub.add_parser("history", help="История курса из БД. Пример: USD/RUB")
    p_hist.add_argument("pair", help="Пара валют: USD/RUB")
    p_hist.add_argument("--limit", "-l", type=int, default=10, help="Количество записей")
    p_hist.set_defaults(func=cmd_history)

    # ── export ─────────────────────────────────────────────────────────────────
    p_exp = sub.add_parser("export", help="Получить и экспортировать в CSV")
    p_exp.add_argument("--base", "-b", default="USD", help="Базовая валюта")
    p_exp.add_argument("--targets", "-t", default=DEFAULT_TARGETS, help="Валюты через запятую")
    p_exp.add_argument("--output", "-o", default=None, help="Путь к файлу")
    p_exp.set_defaults(func=cmd_export)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
