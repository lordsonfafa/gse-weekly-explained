# GSE Weekly, Explained Simply

A beginner-friendly weekly report on the **Ghana Stock Exchange (GSE)**, built with Claude.

Most Ghanaians never follow the stock exchange because market reports are full of jargon. This project turns a week of official GSE prices and Ghanaian economic news into a page anyone can read: what moved, why it matters, and one lesson to learn each week.

**Live report:** https://claude.ai/artifact/UiTeL783rMVkSVuTbKTwus

## What the report shows

1. **The big picture:** the GSE Composite and Financial indices, this week and year to date
2. **Day by day:** a chart of the market's daily close
3. **Winners and losers:** every stock that moved, in a green and red bar chart
4. **Where the trading happened:** the most-traded stocks and why volume matters
5. **The economy in plain words:** policy rate, inflation, T-bills, the cedi and what each means for shares
6. **Stock scorecard:** 19 stocks scored 0–100 on four simple questions
7. **Lesson of the week:** this week, liquidity
8. **Glossary** of every term used

## The stock scorecard model

`src/scorecard.py` ranks each stock within the group (a percentile from 0 to 100) on four factors, then averages them:

| Factor | Question it answers | How it's measured |
|---|---|---|
| Momentum | Has the price been rising? | 0.4 × 4-week change + 0.6 × 12-week change |
| Value | Is it cheap for its profits and assets? | Average rank of P/E and P/B (lower is better; P/E under 2.5 treated as unreliable) |
| Income | Does it pay a good dividend? | Dividend yield |
| Liquidity | Is it easy to buy and sell? | Average GH¢ traded per day on four sampled sessions |

Run it:

```bash
python src/scorecard.py
```

It prints the ranking and writes `data/scorecard_full.json`. No libraries needed beyond Python 3.

## Repository layout

```
data/        cleaned JSON data behind each section of the report
src/         scorecard.py, the scoring model
page/        dashboard.html, the report page (runs inside a Claude artifact)
```

## Data sources

- **Prices and indices:** official GSE daily market summaries and closing prices, gse.com.gh (3 Dec 2026 vs 27 Nov 2026, 5 Nov and 10 Sep)
- **Fundamentals:** stockanalysis.com statistics pages (Sep–Dec 2026); some values implied from stated ratios
- **Economy and events:** Graphic Online, 3News, MyJoyOnline

## How Claude was used

Claude collected the prices and news, cleaned the data, wrote the scoring model in Python, and built the interactive report as a Claude artifact. Every number on the page links back to its source.

## Limitations

- Friday 4 Dec prices were not yet published, so the week runs Friday to Thursday.
- Some P/E, P/B and dividend figures are estimates; treat them as approximate.
- News figures are as reported and not independently verified.

**This is a learning project, not financial advice.**

## Author

[@lordsonfafa](https://github.com/lordsonfafa)
