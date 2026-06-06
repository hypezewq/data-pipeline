"""
Transformer: нормализация и обогащение данных о курсах валют.
"""
from dataclasses import dataclass
from pipeline.extractors.currency import CurrencyRate

CURRENCY_NAMES = {
    "USD": "Доллар США",
    "EUR": "Евро",
    "GBP": "Фунт стерлингов",
    "RUB": "Российский рубль",
    "JPY": "Японская иена",
    "CNY": "Китайский юань",
    "CHF": "Швейцарский франк",
    "TRY": "Турецкая лира",
    "KZT": "Казахстанский тенге",
    "BYN": "Белорусский рубль",
}


@dataclass
class EnrichedRate:
    base: str
    target: str
    rate: float
    rate_rounded: float
    inverse_rate: float          # сколько base за 1 target
    currency_name: str
    date: str


def enrich_rates(rates: list[CurrencyRate]) -> list[EnrichedRate]:
    """Обогащаем сырые данные: название валюты, обратный курс, округление."""
    result = []
    for r in rates:
        result.append(EnrichedRate(
            base=r.base,
            target=r.target,
            rate=r.rate,
            rate_rounded=round(r.rate, 4),
            inverse_rate=round(1 / r.rate, 6) if r.rate else 0,
            currency_name=CURRENCY_NAMES.get(r.target, r.target),
            date=r.date.isoformat(),
        ))
    return result


def filter_by_targets(rates: list[EnrichedRate], targets: list[str]) -> list[EnrichedRate]:
    targets_upper = {t.upper() for t in targets}
    return [r for r in rates if r.target in targets_upper]
