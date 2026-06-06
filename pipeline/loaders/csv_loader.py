"""Loader: экспорт в CSV."""
import csv
from dataclasses import asdict
from pathlib import Path
from datetime import datetime
from pipeline.transformers.currency import EnrichedRate


def export_csv(rates: list[EnrichedRate], output_path: Path | None = None) -> Path:
    """Экспортирует курсы в CSV. Возвращает путь к файлу."""
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = Path(f"rates_{timestamp}.csv")

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["base", "target", "currency_name", "rate_rounded", "inverse_rate", "date"])
        writer.writeheader()
        for rate in rates:
            writer.writerow({
                "base": rate.base,
                "target": rate.target,
                "currency_name": rate.currency_name,
                "rate_rounded": rate.rate_rounded,
                "inverse_rate": rate.inverse_rate,
                "date": rate.date,
            })

    return output_path
