"""
Extractor: тянет курсы валют из открытого API exchangerate-api.com
Бесплатный endpoint, не требует ключа для базовых курсов.
"""
import httpx
from dataclasses import dataclass
from datetime import date

API_URL = "https://open.er-api.com/v6/latest/{base}"


@dataclass
class CurrencyRate:
    base: str
    target: str
    rate: float
    date: date


def fetch_rates(base: str = "USD", targets: list[str] | None = None) -> list[CurrencyRate]:
    """
    Получить курсы валют относительно base.
    targets — список нужных валют, None = все доступные.
    """
    with httpx.Client(timeout=10) as client:
        r = client.get(API_URL.format(base=base.upper()))
        r.raise_for_status()
        data = r.json()

    if data.get("result") != "success":
        raise RuntimeError(f"API error: {data.get('error-type', 'unknown')}")

    rates = data["rates"]
    today = date.today()

    if targets:
        targets = [t.upper() for t in targets]
        rates = {k: v for k, v in rates.items() if k in targets}

    return [
        CurrencyRate(base=base.upper(), target=currency, rate=rate, date=today)
        for currency, rate in rates.items()
    ]
