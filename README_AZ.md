<img src="./assets/banner.svg" width="100%" alt="Crypto Trends">

[English](README_EN.md) · [Русский](README.md) · **Azərbaycan**

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python">
  <img src="https://img.shields.io/badge/API-CoinGecko-green" alt="API">
  <img src="https://img.shields.io/badge/Analysis-Trends-brightgreen" alt="Analysis">
  <img src="https://img.shields.io/badge/RSI-SMA-orange" alt="Indicators">

  <h1>📊 Crypto Trend Analyzer</h1>
  <p><em>Kriptovalyuta analizi, ASCII qrafiklər, texniki göstəricilər və proqnozlar birbaşa terminalda</em></p>
</div>

---

## 🚀 İmkanlar

| İmkan | Təsvir |
|-------------|----------|
| **🌐 Real məlumatlar** | CoinGecko API (açarsız) |
| **📈 Qrafiklər** | Rəngli ASCII şam qrafikləri |
| **📊 Göstəricilər** | SMA (7, 25), RSI (14), dəyişkənlik |
| **🔮 Proqnoz** | 7 gün irəliyə xətti reqressiya |
| **📋 Məlumat** | Qiymət, bazar kapitallaşması, həcm, ATH |
| **💾 İxrac** | Excel və ya Google Sheets üçün CSV-yə yazmaq |
| **🎨 Aydın interfeys** | Cədvəllər, panellər və irəliləyiş zolağı (rich) |
| **🐍 Təmiz kod** | Dataclasses, OOP və tip işarələri |

---

## 📸 Nümunə çıxış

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

## 📦 Quraşdırma

```bash
# Клонируем
git clone https://github.com/YOUR_USERNAME/Crypto_Trend_Analyzer.git
cd Crypto_Trend_Analyzer

# Устанавливаем зависимости
pip install -r requirements.txt
```

---

## 🎮 İstifadə

### İnteraktiv rejim (tövsiyə olunur)
```bash
python crypto_analyzer.py
```
1. Siyahıdan kriptovalyuta seçin və ya özünüzünkünü daxil edin
2. Analiz dövrünü seçin
3. Qrafik, göstəricilər və proqnoz alın
4. İstəsəniz CSV-yə ixrac edin

### Demo rejimi
```bash
python crypto_analyzer.py --demo
```
Bitcoin-in 30 günlük analizi — dərhal, sual olmadan.

---

## ⚙️ Texniki təfərrüatlar

### Göstəricilər
- **SMA (Simple Moving Average)** — 7 və 25 dövr
- **RSI (Relative Strength Index)** — 14 dövr (həddindən artıq alış 70-dən yuxarı, həddindən artıq satış 30-dan aşağı)
- **Dəyişkənlik** — gündəlik dəyişikliklərə əsasən illik (√252)

### Proqnoz
Son 7 gün əsasında xətti reqressiya. Sadədir, amma trendi aydın göstərir.

### API
CoinGecko ictimai API — **qeydiyyatsız və API açarsız**, pulsuz və qanuni.

---

## 🧠 Nə öyrənəcəksiniz (portfel üçün)

| Bacarıq | Harada görünür |
|-------|-----------------|
| **REST API** | CoinGecko sorğuları və JSON-un işlənməsi |
| **Pandas** | Dataframe-lər və zaman sıraları |
| **Matplotlib style** | ASCII vizuallaşdırma (OOP yanaşması) |
| **Texniki analiz** | SMA, RSI və dəyişkənlik |
| **Rich library** | Daha dolğun CLI: cədvəllər, panellər və irəliləyiş |
| **Xətaların işlənməsi** | try/except, taym-autlar və fallback |
| **Təmiz kod** | dataclasses, type hints və modulluq |

---

## 📁 Struktur

```
Crypto_Trend_Analyzer/
├── crypto_analyzer.py     ← Главный скрипт (вся логика)
├── requirements.txt       ← Зависимости
└── README.md              ← Этот файл
```

---

## 📄 Lisenziya

MIT — istədiyiniz kimi istifadə edin, fork edin, təkmilləşdirin və sifarişçilərə göstərin.

---

## ⭐ Dəstək

Layihə faydalıdırsa, GitHub-da ulduz qoyun və onu Upwork portfelinizə əlavə edin.
