# IPO Market Readiness (CrewAI + DeepSeek)

## Business Problem
When a company considers an IPO, investors and management need a clear view of whether current market conditions are supportive and what financial risks could affect valuation and post-IPO performance. This CrewAI project addresses **IPO market readiness** by turning “market noise” into a structured report: it identifies key market trends, translates those trends into financial implications (growth, margins, valuation multiples, and diligence risks), and then produces an executive-ready IPO summary.

## Agent Collaboration (How It Works)
The crew runs **sequentially** with three specialized agents:
1. **Market Researcher** gathers the latest IPO-relevant conditions for the input topic and outputs **exactly 5 key market trends**.
2. **Financial Analyst** consumes Task 1’s output and analyzes the **financial implications** of each trend (how it can influence growth expectations, margins, valuation multiples, and associated risks to diligence).
3. **Investment Writer** combines outputs from Tasks 1 and 2 to draft a professional **IPO summary report** designed for decision-makers.

## Challenges
One core challenge is **managing context dependencies between agents**. Because Task 2 must use Task 1’s output (and Task 3 must use both Task 1 and Task 2), the report quality depends on maintaining consistent formatting, topic alignment, and completeness across sequential tasks. If Task 1 is vague or Task 2 fails to ground its analysis in the provided trends, the final executive summary can drift or become less decision-oriented.

## What I Would Improve With More Time
If I had more time, I would add **custom tools for real-time market data**, such as:
- pulling the IPO calendar / recent IPO pricing comps,
- fetching current macro proxies (rates, volatility),
- and summarizing comparable companies’ trading performance.

This would reduce reliance on “model-only” general knowledge and make trend identification and risk assessment more data-driven.

## Setup & Run
1. Install dependencies: `pip install -r requirements.txt`
2. Configure DeepSeek: set `DEEPSEEK_API_KEY` in `./.env`
3. Run: `python crew.py`

