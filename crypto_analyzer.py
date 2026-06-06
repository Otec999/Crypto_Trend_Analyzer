#!/usr/bin/env python3
"""
Crypto Trend Analyzer — анализируй тренды криптовалют, строй графики
и получай прогнозы прямо в терминале.

Возможности:
  • Реальные данные с CoinGecko API (без API-ключа)
  • Анализ трендов (SMA, RSI, волатильность)
  • Красивые ASCII-графики и таблицы
  • Экспорт результатов
  • Русскоязычный интерфейс
"""

import io
import sys

# Принудительный UTF-8 для Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import json
import csv
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass
from typing import Optional
import math

# Доп. библиотеки
try:
    import requests
except ImportError:
    print("Установи requests: pip install requests")
    sys.exit(1)

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.layout import Layout
    from rich.prompt import Prompt, FloatPrompt, IntPrompt, Confirm
    from rich.text import Text
    from rich import box
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich.columns import Columns
except ImportError:
    print("Установи rich: pip install rich")
    sys.exit(1)

try:
    import pandas as pd
except ImportError:
    print("Установи pandas: pip install pandas")
    sys.exit(1)


# ======================================================================
# КОНФИГУРАЦИЯ
# ======================================================================

COINGECKO_BASE = "https://api.coingecko.com/api/v3"
REQUEST_TIMEOUT = 15  # сек

# Список популярных криптовалют для быстрого выбора
POPULAR_COINS = {
    "1":  {"id": "bitcoin",       "symbol": "BTC",  "name": "Bitcoin"},
    "2":  {"id": "ethereum",      "symbol": "ETH",  "name": "Ethereum"},
    "3":  {"id": "tether",        "symbol": "USDT", "name": "Tether"},
    "4":  {"id": "ripple",        "symbol": "XRP",  "name": "XRP"},
    "5":  {"id": "cardano",       "symbol": "ADA",  "name": "Cardano"},
    "6":  {"id": "solana",        "symbol": "SOL",  "name": "Solana"},
    "7":  {"id": "dogecoin",      "symbol": "DOGE", "name": "Dogecoin"},
    "8":  {"id": "polkadot",      "symbol": "DOT",  "name": "Polkadot"},
    "9":  {"id": "avalanche-2",   "symbol": "AVAX", "name": "Avalanche"},
    "10": {"id": "chainlink",     "symbol": "LINK", "name": "Chainlink"},
}

# Цвета для свечных графиков (ANSI)
GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"


# ======================================================================
# МОДЕЛЬ ДАННЫХ
# ======================================================================

@dataclass
class CoinInfo:
    """Базовая информация о монете."""
    coin_id: str
    symbol: str
    name: str
    current_price_usd: float = 0.0
    market_cap_usd: float = 0.0
    volume_24h_usd: float = 0.0
    price_change_24h_pct: float = 0.0
    price_change_7d_pct: float = 0.0
    ath_usd: float = 0.0
    ath_date: str = ""
    last_updated: str = ""


@dataclass
class PriceHistory:
    """История цен для анализа."""
    coin_id: str
    days: int
    prices: list  # [(timestamp, price), ...]
    sma_7: Optional[list] = None       # скользящая средняя (7)
    sma_25: Optional[list] = None      # скользящая средняя (25)
    rsi_14: Optional[list] = None      # RSI (14)
    volatility: float = 0.0

    def to_dataframe(self) -> pd.DataFrame:
        df = pd.DataFrame(self.prices, columns=["timestamp", "price"])
        df["date"] = pd.to_datetime(df["timestamp"], unit="ms")
        return df


# ======================================================================
# ЗАПРОСЫ К COINGECKO (БЕЗ API-КЛЮЧА)
# ======================================================================

console = Console()


def fetch_price_history(coin_id: str, days: int = 30) -> Optional[PriceHistory]:
    """
    Запрашивает историю цен у CoinGecko.
    days: 1, 7, 14, 30, 90, 180, 365, max
    """
    url = f"{COINGECKO_BASE}/coins/{coin_id}/market_chart"
    params = {"vs_currency": "usd", "days": days}

    try:
        resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()

        prices = [(ts, price) for ts, price in data.get("prices", [])]
        if not prices:
            console.print(f"[red]Ошибка: пустой ответ для {coin_id}[/]")
            return None

        ph = PriceHistory(coin_id=coin_id, days=days, prices=prices)
        ph.sma_7 = _calc_sma(prices, 7)
        ph.sma_25 = _calc_sma(prices, 25)
        ph.rsi_14 = _calc_rsi(prices, 14)
        ph.volatility = _calc_volatility(prices)
        return ph

    except requests.exceptions.RequestException as e:
        console.print(f"[red]Ошибка сети: {e}[/]")
        return None
    except (KeyError, ValueError, json.JSONDecodeError) as e:
        console.print(f"[red]Ошибка данных: {e}[/]")
        return None


def fetch_coin_info(coin_id: str) -> Optional[CoinInfo]:
    """Запрашивает текущую информацию о монете."""
    url = f"{COINGECKO_BASE}/coins/{coin_id}"
    params = {
        "localization": "false",
        "tickers": "false",
        "community_data": "false",
        "developer_data": "false",
        "sparkline": "false",
    }

    try:
        resp = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()

        market_data = data.get("market_data", {})

        return CoinInfo(
            coin_id=coin_id,
            symbol=data.get("symbol", "").upper(),
            name=data.get("name", coin_id),
            current_price_usd=market_data.get("current_price", {}).get("usd", 0),
            market_cap_usd=market_data.get("market_cap", {}).get("usd", 0),
            volume_24h_usd=market_data.get("total_volume", {}).get("usd", 0),
            price_change_24h_pct=market_data.get("price_change_percentage_24h", 0) or 0,
            price_change_7d_pct=market_data.get("price_change_percentage_7d", 0) or 0,
            ath_usd=market_data.get("ath", {}).get("usd", 0),
            ath_date=market_data.get("ath_date", {}).get("usd", "") if market_data.get("ath_date") else "",
            last_updated=data.get("last_updated", ""),
        )
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Ошибка сети: {e}[/]")
        return None


# ======================================================================
# ТЕХНИЧЕСКИЕ ИНДИКАТОРЫ
# ======================================================================

def _calc_sma(prices: list, period: int) -> list:
    """Простая скользящая средняя (SMA)."""
    prices_only = [p[1] for p in prices]
    sma = []
    for i in range(len(prices_only)):
        if i < period - 1:
            sma.append(None)
        else:
            window = prices_only[i - period + 1 : i + 1]
            sma.append(round(sum(window) / period, 2))
    return sma


def _calc_rsi(prices: list, period: int = 14) -> list:
    """Relative Strength Index (RSI)."""
    prices_only = [p[1] for p in prices]
    rsi = []

    if len(prices_only) < period + 1:
        return [None] * len(prices_only)

    gains = []
    losses = []

    for i in range(1, len(prices_only)):
        diff = prices_only[i] - prices_only[i - 1]
        gains.append(max(diff, 0))
        losses.append(max(-diff, 0))

    for i in range(len(prices_only)):
        if i < period:
            rsi.append(None)
        else:
            avg_gain = sum(gains[i - period : i]) / period
            avg_loss = sum(losses[i - period : i]) / period
            if avg_loss == 0:
                rsi.append(100.0)
            else:
                rs = avg_gain / avg_loss
                rsi.append(round(100 - (100 / (1 + rs)), 1))
    return rsi


def _calc_volatility(prices: list) -> float:
    """Годовая волатильность на основе дневных изменений."""
    prices_only = [p[1] for p in prices]
    if len(prices_only) < 2:
        return 0.0

    returns = []
    for i in range(1, len(prices_only)):
        if prices_only[i - 1] != 0:
            returns.append((prices_only[i] - prices_only[i - 1]) / prices_only[i - 1])

    if not returns:
        return 0.0

    mean = sum(returns) / len(returns)
    variance = sum((r - mean) ** 2 for r in returns) / len(returns)
    daily_std = math.sqrt(variance)

    # Годовая волатильность (252 торговых дня)
    return round(daily_std * math.sqrt(252) * 100, 2)


# ======================================================================
# ВИЗУАЛИЗАЦИЯ
# ======================================================================

def print_coin_info(info: CoinInfo) -> None:
    """Красивый вывод информации о монете."""
    # Определяем цвет изменения цены
    color_24h = "green" if info.price_change_24h_pct >= 0 else "red"
    color_7d = "green" if info.price_change_7d_pct >= 0 else "red"
    sign_24h = "+" if info.price_change_24h_pct >= 0 else ""
    sign_7d = "+" if info.price_change_7d_pct >= 0 else ""

    table = Table(title=f"[bold cyan]{info.name} ({info.symbol})[/]", box=box.ROUNDED)
    table.add_column("Показатель", style="bold white")
    table.add_column("Значение", justify="right")

    table.add_row("Цена (USD)", f"${info.current_price_usd:,.2f}")
    table.add_row("Рыночная капитализация", f"${info.market_cap_usd:,.0f}")
    table.add_row("Объём за 24ч", f"${info.volume_24h_usd:,.0f}")
    table.add_row(
        "Изменение за 24ч",
        f"[{color_24h}]{sign_24h}{info.price_change_24h_pct:.2f}%[/]",
    )
    table.add_row(
        "Изменение за 7д",
        f"[{color_7d}]{sign_7d}{info.price_change_7d_pct:.2f}%[/]",
    )
    table.add_row("Максимум (ATH)", f"${info.ath_usd:,.2f}")
    if info.ath_date:
        dt = datetime.fromisoformat(info.ath_date.replace("Z", "+00:00"))
        table.add_row("Дата ATH", dt.strftime("%d.%m.%Y"))

    console.print(table)


def print_ascii_chart(history: PriceHistory, height: int = 15, width: int = 60) -> None:
    """
    Рисует ASCII-график цен и SMA.
    Зелёные свечи = рост, красные = падение.
    """
    prices_only = [p[1] for p in history.prices]

    if len(prices_only) < 2:
        console.print("[red]Недостаточно данных для графика[/]")
        return

    # SMA для отображения
    sma7 = [s for s in (history.sma_7 or []) if s is not None]
    sma25 = [s for s in (history.sma_25 or []) if s is not None]

    min_price = min(prices_only)
    max_price = max(prices_only)
    price_range = max_price - min_price or 1

    # Определяем тренд
    trend = "🟢 Bullish" if prices_only[-1] > prices_only[0] else "🔴 Bearish"
    change_pct = ((prices_only[-1] - prices_only[0]) / prices_only[0]) * 100

    # Заголовок графика
    days_str = f"{history.days}д" if history.days <= 365 else "всё время"
    console.print(
        Panel(
            f"[bold]📈 {history.coin_id.upper()} — график за {days_str}[/]\n"
            f"Тренд: {trend}  |  Изменение: {change_pct:+.2f}%  |  "
            f"Волатильность: {history.volatility}%",
            border_style="cyan",
        )
    )

    # Рисуем свечной график
    step = max(1, len(prices_only) // width)
    sampled = prices_only[::step][:width]

    if len(sampled) < 2:
        sampled = prices_only[:2]

    # Нормализация
    scaled = []
    for p in sampled:
        pos = int((p - min_price) / price_range * (height - 1))
        scaled.append(max(0, min(height - 1, pos)))

    # Отрисовка строк (сверху вниз)
    price_labels = []
    for row in range(height - 1, -1, -1):
        line = ""
        for i, p in enumerate(sampled):
            pos = scaled[i]
            if pos == row:
                # Определяем цвет свечи
                if i > 0 and sampled[i] >= sampled[i - 1]:
                    line += f"{GREEN}█{RESET}"
                elif i > 0:
                    line += f"{RED}█{RESET}"
                else:
                    line += "█"
            elif pos > row:
                # Вертикальная линия для SMA
                line += "│"
            else:
                line += " "

        # Подпись цены слева
        price_at_row = min_price + (price_range / (height - 1)) * row
        label = f"${price_at_row:,.2f}".rjust(12)
        console.print(f"{label} {line}")

    # Ось X (даты)
    dates = [datetime.fromtimestamp(p[0] / 1000) for p in history.prices[::step][:width]]
    if dates:
        x_labels = ""
        interval = max(1, len(dates) // 5)
        for i, dt in enumerate(dates):
            if i % interval == 0:
                x_labels += dt.strftime("%d.%m")
                if i < len(dates) - 1:
                    x_labels += " " * (interval - 1)
        console.print("              " + x_labels)

    # Легенда
    console.print(f"\n{GREEN}█{RESET} Рост    {RED}█{RESET} Падение    │ Вертикальная шкала")
    console.print()


def print_rsi_chart(history: PriceHistory, width: int = 60) -> None:
    """ASCII-график RSI."""
    rsi_values = [r for r in (history.rsi_14 or []) if r is not None]

    if len(rsi_values) < 2:
        return

    console.print("[bold]📊 RSI (14):[/]")

    # Текущий RSI
    current_rsi = rsi_values[-1]
    rsi_color = "green" if 30 <= current_rsi <= 70 else ("red" if current_rsi > 70 else "yellow")
    rsi_status = (
        "Перекупленность (Overbought)" if current_rsi > 70
        else "Перепроданность (Oversold)" if current_rsi < 30
        else "Нейтральная зона"
    )
    console.print(f"  Текущий RSI: [{rsi_color}]{current_rsi:.1f}[/] — {rsi_status}")

    # Мини-график RSI
    step = max(1, len(rsi_values) // width)
    sampled = rsi_values[::step][:width]

    if len(sampled) < 2:
        return

    for level in [70, 50, 30]:
        line = f"{'Перекупленность' if level == 70 else 'Середина' if level == 50 else 'Перепроданность'}: ".rjust(18)
        for val in sampled:
            if val is None:
                line += " "
            elif abs(val - level) < 5:
                line += "•"
            elif val > level:
                line += "↑" if level < 50 else " "
            else:
                line += "↓" if level > 50 else " "
        console.print(f"  {line} (RSI={level})")

    console.print()


def print_predictions(history: PriceHistory) -> None:
    """Простой прогноз на основе тренда."""
    prices_only = [p[1] for p in history.prices]
    if len(prices_only) < 7:
        return

    # Простая линейная регрессия (последние 7 дней)
    recent = prices_only[-7:]
    x = list(range(7))
    n = len(x)
    slope = (n * sum(x[i] * recent[i] for i in range(n)) - sum(x) * sum(recent)) / (
        n * sum(xi**2 for xi in x) - sum(x) ** 2
    )
    intercept = (sum(recent) - slope * sum(x)) / n

    # Прогноз на 7 дней вперёд
    predicted = []
    for i in range(7, 14):
        predicted.append(slope * i + intercept)

    change = ((predicted[-1] - recent[-1]) / recent[-1]) * 100

    # Таблица прогноза
    table = Table(title="[bold magenta]🔮 Прогноз на 7 дней[/]", box=box.ROUNDED)
    table.add_column("День", style="cyan")
    table.add_column("Прогноз (USD)", justify="right")
    table.add_column("Изменение", justify="right")

    days_of_week = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    for i, pred in enumerate(predicted):
        day_name = days_of_week[i % 7]
        pct_change = ((pred - prices_only[-1]) / prices_only[-1]) * 100
        color = "green" if pct_change >= 0 else "red"
        sign = "+" if pct_change >= 0 else ""
        table.add_row(
            f"День {i+1} ({day_name})",
            f"${pred:,.2f}",
            f"[{color}]{sign}{pct_change:.2f}%[/]",
        )

    console.print(table)

    # Вердикт
    direction = "рост 📈" if change > 0 else "снижение 📉"
    console.print(
        Panel(
            f"[bold]Прогноз:[/] ожидается {direction} на {abs(change):.2f}% "
            f"в течение недели\n"
            f"[dim]На основе линейной регрессии последних 7 дней[/]",
            border_style="magenta",
        )
    )
    console.print()


# ======================================================================
# ЭКСПОРТ
# ======================================================================

def export_to_csv(history: PriceHistory, filename: str = "export.csv") -> None:
    """Экспорт истории цен в CSV."""
    filepath = Path(filename)
    try:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "date", "price_usd", "sma_7", "sma_25", "rsi_14"])

            for i, (ts, price) in enumerate(history.prices):
                dt = datetime.fromtimestamp(ts / 1000).strftime("%Y-%m-%d %H:%M")
                sma7 = history.sma_7[i] if history.sma_7 and i < len(history.sma_7) else ""
                sma25 = history.sma_25[i] if history.sma_25 and i < len(history.sma_25) else ""
                rsi = history.rsi_14[i] if history.rsi_14 and i < len(history.rsi_14) else ""
                writer.writerow([ts, dt, price, sma7, sma25, rsi])

        console.print(f"[green]✓ Данные экспортированы в {filepath.resolve()}[/]")
    except IOError as e:
        console.print(f"[red]Ошибка записи: {e}[/]")


# ======================================================================
# ИНТЕРАКТИВНЫЙ РЕЖИМ
# ======================================================================

def select_coin() -> str:
    """Диалог выбора криптовалюты."""
    console.print("[bold]Выберите криптовалюту:[/]\n")

    # Список популярных
    table = Table(box=box.SIMPLE)
    table.add_column("№", style="dim")
    table.add_column("Название", style="cyan")
    table.add_column("Символ", style="yellow")
    table.add_column("ID (CoinGecko)", style="dim")

    for key, coin in POPULAR_COINS.items():
        table.add_row(key, coin["name"], coin["symbol"], coin["id"])

    console.print(table)
    console.print()

    # Свой вариант
    choice = Prompt.ask(
        "Введите номер или ID монеты (или 'своя' для ручного ввода)",
        default="1",
    )

    if choice in POPULAR_COINS:
        return POPULAR_COINS[choice]["id"]

    if choice.lower() in ("своя", "custom", "manual"):
        return Prompt.ask("Введите ID монеты с CoinGecko", default="bitcoin")

    # Возможно, пользователь ввёл ID напрямую
    return choice


def select_period() -> int:
    """Диалог выбора периода анализа."""
    console.print("\n[bold]Период анализа:[/]")
    periods = {
        "1": "1 день",
        "7": "7 дней",
        "30": "30 дней (месяц)",
        "90": "90 дней (квартал)",
        "180": "180 дней (полгода)",
        "365": "365 дней (год)",
        "max": "Максимум",
    }

    for key, desc in periods.items():
        console.print(f"  {key}. {desc}")

    choice = Prompt.ask("Ваш выбор", default="30")

    if choice == "max":
        return 365 * 5  # ~5 лет
    return int(choice)


def analyze_session() -> None:
    """Полный сеанс анализа."""

    # Выбор монеты
    coin_id = select_coin()

    # Получаем информацию
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task1 = progress.add_task(f"Загружаю информацию о {coin_id}...", total=None)
        info = fetch_coin_info(coin_id)
        progress.remove_task(task1)

    if not info:
        console.print("[red]Не удалось получить информацию. Проверьте ID монеты.[/]")
        return

    # Вывод информации
    console.clear()
    print_coin_info(info)
    console.print()

    # Выбор периода
    days = select_period()
    console.print()

    # Загружаем историю
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task2 = progress.add_task(f"Загружаю историю за {days} дней...", total=None)
        history = fetch_price_history(coin_id, days)
        progress.remove_task(task2)

    if not history:
        console.print("[red]Не удалось загрузить историю цен.[/]")
        return

    # Анализ
    console.clear()
    print_ascii_chart(history)
    print_rsi_chart(history)
    print_predictions(history)

    # Экспорт
    if Confirm.ask("Экспортировать данные в CSV?", default=True):
        filename = f"{coin_id}_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
        export_to_csv(history, filename)
        console.print()

    # Повтор?
    console.print()
    if Confirm.ask("Проанализировать ещё одну монету?", default=False):
        console.clear()
        analyze_session()


# ======================================================================
# ДЕМО-РЕЖИМ
# ======================================================================

def quick_demo() -> None:
    """Демо с Bitcoin за 30 дней."""
    coin_id = "bitcoin"
    days = 30

    console.print(Panel("🚀 [bold]Crypto Trend Analyzer — Демо[/]", border_style="cyan"))
    console.print()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task1 = progress.add_task("Загружаю Bitcoin...", total=None)
        info = fetch_coin_info(coin_id)
        history = fetch_price_history(coin_id, days)
        progress.remove_task(task1)

    if not info or not history:
        console.print("[red]Демо-режим недоступен (нет соединения).[/]")
        return

    console.clear()
    print_coin_info(info)
    console.print()
    print_ascii_chart(history)
    print_rsi_chart(history)
    print_predictions(history)


# ======================================================================
# ТОЧКА ВХОДА
# ======================================================================

def print_banner() -> None:
    """Красивый баннер."""
    banner = Text()
    banner.append("╔════════════════════════════════════════════════════╗\n", style="cyan")
    banner.append("║      Crypto Trend Analyzer v1.0                  ║\n", style="bold cyan")
    banner.append("║      Анализ криптовалют • Графики • Прогнозы     ║\n", style="dim white")
    banner.append("╚════════════════════════════════════════════════════╝\n", style="cyan")
    console.print(Panel(banner, box=box.DOUBLE_EDGE, border_style="bright_cyan", padding=(1, 2)))
    console.print()


def main():
    args = [a.lower() for a in sys.argv[1:]]

    print_banner()

    if "--demo" in args or "-d" in args:
        quick_demo()
    elif "--help" in args or "-h" in args:
        console.print(
            Panel(
                "[bold]Использование:[/]\n"
                "  python crypto_analyzer.py          → интерактивный режим\n"
                "  python crypto_analyzer.py --demo   → демо с Bitcoin\n"
                "  python crypto_analyzer.py --help   → это сообщение",
                title="Crypto Trend Analyzer",
                border_style="cyan",
            )
        )
    else:
        analyze_session()

    console.print("[dim]Спасибо за использование Crypto Trend Analyzer! 🚀[/]")


if __name__ == "__main__":
    main()
