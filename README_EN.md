<img src="./assets/banner.svg" width="100%" alt="Crypto Trends">

**English** · [Русский](README.md) · [Azərbaycan](README_AZ.md)

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python">
  <img src="https://img.shields.io/badge/API-CoinGecko-green" alt="API">
  <img src="https://img.shields.io/badge/Analysis-Trends-brightgreen" alt="Analysis">
  <img src="https://img.shields.io/badge/RSI-SMA-orange" alt="Indicators">

  <h1>📊 Crypto Trend Analyzer</h1>
  <p><em>Cryptocurrency analysis, ASCII charts, technical indicators, and forecasts right in the terminal</em></p>
</div>

---

## 🚀 Features

| Feature | Description |
|-------------|----------|
| **🌐 Real data** | CoinGecko API (no API key) |
| **📈 Charts** | Color ASCII candlestick charts |
| **📊 Indicators** | SMA (7, 25), RSI (14), volatility |
| **🔮 Forecast** | Linear regression 7 days ahead |
| **📋 Info** | Price, market cap, volume, ATH |
| **💾 Export** | Save to CSV for Excel or Google Sheets |
| **🎨 Clear UI** | Tables, panels, and a progress bar (rich) |
| **🐍 Clean code** | Dataclasses, OOP, and type hints |

---

## 📸 Sample output

```
╔══════════════════════════════════════════════════════════════════╗
║              Crypto Trend Analyzer v1.0                         ║
║         Анализ криптовалют • Графики • Прогнозы                 ║
╚══════════════════════════════════════════════════════════════════╝

┌──────────────────────── Bitcoin (BTC) ────────────────────────┐
│ Показатель                       Значение                     │
├───────────────────────────────────────────────────────────────┤
│ Цена (USD)                          $67,432.15                │
│ Рыночная капитализация         $1,324,567,890,000             │
│ Объём за 24ч                     $45,678,912,000              │
│ Изменение за 24ч                              +2.34%          │
│ Изменение за 7д                               +5.67%          │
│ Максимум (ATH)                            $73,750.07          │
│ Дата ATH                                  14.03.2024          │
└───────────────────────────────────────────────────────────────┘

📈 BTC — график за 30 дней
Тренд: 🟢 Bullish | Изменение: +8.45% | Волатильность: 45.23%

   $67,432 ████████
   $66,500 ████  ██
   ... цветной ASCII-график ...

🔮 Прогноз на 7 дней
┌──────────┬────────────────┬──────────────┐
│ День     │ Прогноз (USD)  │ Изменение    │
├──────────┼────────────────┼──────────────┤
│ День 1   │ $67,890.12     │ +0.68%       │
│ День 2   │ $68,234.56     │ +1.19%       │
│ ...      │ ...            │ ...          │
└──────────┴────────────────┴──────────────┘
```

---

## 📦 Installation

```bash
# Клонируем
git clone https://github.com/YOUR_USERNAME/Crypto_Trend_Analyzer.git
cd Crypto_Trend_Analyzer

# Устанавливаем зависимости
pip install -r requirements.txt
```

---

## 🎮 Usage

### Interactive mode (recommended)
```bash
python crypto_analyzer.py
```
1. Pick a cryptocurrency from the list, or type your own
2. Choose the analysis period
3. Get a chart, indicators, and a forecast
4. Export to CSV if you want

### Demo mode
```bash
python crypto_analyzer.py --demo
```
Bitcoin over 30 days, immediately, with no questions.

---

## ⚙️ Technical details

### Indicators
- **SMA (Simple Moving Average)** — 7 and 25 periods
- **RSI (Relative Strength Index)** — 14 periods (overbought above 70, oversold below 30)
- **Volatility** — annualized from daily changes (√252)

### Forecast
Linear regression on the last 7 days. Simple, but it makes the trend easy to see.

### API
CoinGecko public API — **no sign-up and no API key**, free and legal.

---

## 🧠 What you will learn (for a portfolio)

| Skill | Where it is used |
|-------|-----------------|
| **REST API** | CoinGecko requests and JSON handling |
| **Pandas** | Dataframes and time series |
| **Matplotlib style** | ASCII visualization (an OOP approach) |
| **Technical analysis** | SMA, RSI, and volatility |
| **Rich library** | A richer CLI: tables, panels, and progress |
| **Error handling** | try/except, timeouts, and fallback |
| **Clean code** | dataclasses, type hints, and modularity |

---

## 📁 Structure

```
Crypto_Trend_Analyzer/
├── crypto_analyzer.py     ← Главный скрипт (вся логика)
├── requirements.txt       ← Зависимости
└── README.md              ← Этот файл
```

---

## 📄 License

MIT — do what you like with it: fork it, improve it, and show it to clients.

---

## ⭐ Support

If the project is useful, star it on GitHub and add it to your Upwork portfolio.
