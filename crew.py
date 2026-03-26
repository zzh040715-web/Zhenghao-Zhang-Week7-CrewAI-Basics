import os

#
# NumPy's macOS sanity check can hang in some sandboxed environments.
# Set an env var to skip it before importing libraries that depend on NumPy.
#
os.environ.setdefault("NUMPY_DISABLE_MAC_OS_CHECK", "1")
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")

from dotenv import load_dotenv
from crewai import Agent, Crew, Process, Task, LLM


load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY:
    raise ValueError("Missing DEEPSEEK_API_KEY. Add it to your `.env` file.")

# DeepSeek LLM configuration for CrewAI (via LiteLLM under the hood).
DEEPSEEK_LLM = LLM(
    model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
    base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"),
    api_key=DEEPSEEK_API_KEY,
    temperature=float(os.getenv("DEEPSEEK_TEMPERATURE", "0.2")),
)


def build_crew() -> Crew:
    """
    Minimal starter crew. Customize `role`, `goal`, and tasks for your assignment.
    """

    market_researcher = Agent(
        role="Market Researcher",
        goal=(
            "Deliver exactly 5 IPO-market and industry trend signals for the given topic/market. "
            "For each trend, provide: (1) what is happening, and (2) why it matters for IPO markets."
        ),
        backstory=(
            "You are a seasoned market research strategist who previously worked with IPO advisory teams. "
            "You combine top-down macro indicators (rates, liquidity, risk appetite) with bottom-up industry "
            "signals (competitive intensity, customer traction, regulatory pressure). You have a habit of "
            "turning scattered observations into structured, decision-ready evidence. When information is "
            "uncertain, you clearly label assumptions and still provide measurable, actionable outputs."
        ),
        llm=DEEPSEEK_LLM,
        verbose=True,
    )

    financial_analyst = Agent(
        role="Financial Analyst",
        goal=(
            "Analyze the financial implications of the 5 trends: for each trend, produce "
            "(1) a likely impact on growth expectations and margins, "
            "(2) an expected effect on valuation multiples, and "
            "(3) one key risk plus what to diligence."
        ),
        backstory=(
            "You are an investment-grade financial analyst with experience across sell-side coverage "
            "and underwriting-style diligence. You translate research into financial interpretation, "
            "connecting market conditions to earnings quality, balance-sheet resilience, cash runway, "
            "and downside protection. Your output is calibrated for an investment committee: "
            "clear assumptions, explicit risk drivers, and practical questions that a team can answer "
            "during diligence."
        ),
        llm=DEEPSEEK_LLM,
        verbose=True,
    )

    investment_writer = Agent(
        role="Investment Writer",
        goal=(
            "Compile a professional executive summary for an IPO market report: "
            "include a 1-paragraph thesis, 5 bullet takeaways, "
            "a 'key risks' section with at least 5 bullets, "
            "and a 'recommended next steps' section with at least 5 actions."
        ),
        backstory=(
            "You are a disciplined investment communications specialist who writes for executives and "
            "investment committees. You know how to compress complex analysis into crisp language without "
            "losing the nuance of risks and assumptions. You keep the narrative consistent with the "
            "research and analysis sections, and you format outputs so they can be dropped into a "
            "slide deck or report immediately."
        ),
        llm=DEEPSEEK_LLM,
        verbose=True,
    )

    # Task 1: Research (must output exactly 5 trends)
    market_research_task = Task(
        description=(
            "Research current market conditions for the given topic: `{topic}`. "
            "Return exactly 5 key market trends. Each trend must include a brief explanation "
            "(what is happening) and why it matters for IPO markets."
        ),
        agent=market_researcher,
        expected_output="A detailed list of 5 key market trends.",
    )

    # Task 2: Analyze financial implications of Task 1 output
    financial_analysis_task = Task(
        description=(
            "Analyze the financial implications of the 5 trends from Task 1 for IPO investors. "
            "For each trend, explain how it could affect growth expectations, margins, valuation "
            "multiples, and key risks (including what to watch during diligence)."
        ),
        agent=financial_analyst,
        context=[market_research_task],
        expected_output=(
            "A trend-by-trend financial implications analysis for the 5 trends from Task 1."
        ),
    )

    # Task 3: Draft IPO summary report using outputs from Task 1 and Task 2
    investment_writing_task = Task(
        description=(
            "Draft an IPO summary report for the given topic: `{topic}` using outputs from Task 1 "
            "(5 market trends) and Task 2 (financial implications). "
            "The report must be executive-ready and decision-oriented."
        ),
        agent=investment_writer,
        context=[market_research_task, financial_analysis_task],
        expected_output=(
            "A complete IPO summary report that integrates Task 1 and Task 2 findings."
        ),
    )

    return Crew(
        agents=[market_researcher, financial_analyst, investment_writer],
        tasks=[market_research_task, financial_analysis_task, investment_writing_task],
        process=Process.sequential,
    )


if __name__ == "__main__":
    # Running this file will require a valid `DEEPSEEK_API_KEY` in your `.env`.
    crew = build_crew()
    sample_topic = "A tech company preparing for a 2026 IPO"
    try:
        result = crew.kickoff(inputs={"topic": sample_topic})
        print(result)
    except Exception as e:
        print(f"Kickoff failed: {type(e).__name__}: {e}")
        import sys

        sys.exit(1)
