import asyncio
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

from agent import run_request
from measures import measures
from weather import fetch_weather


def series(city: str, country: str, start: str, end: str, measure: str) -> list[float]:
    rows = fetch_weather(city, country, start, end)["rows"]
    return [row["value"] for row in rows if row["label"].endswith(" " + measures.label(measure))]


oslo = series("Oslo", "Norway", "2024-01-01", "2024-01-07", "temp_max")
rome = series("Rome", "Italy", "2024-01-01", "2024-01-07", "temp_min")
madrid = series("Madrid", "Spain", "2024-06-01", "2024-06-07", "precipitation")
paris = series("Paris", "France", "2024-07-01", "2024-07-07", "temp_max")
bergen = series("Bergen", "Norway", "2024-10-01", "2024-10-07", "precipitation")

cases = [
    {
        "question": "What was the highest daily maximum temperature in Oslo, Norway from 2024-01-01 to 2024-01-07?",
        "answered": True,
        "numbers": [max(oslo)],
        "mentions": ["Oslo"],
    },
    {
        "question": "What was the lowest daily minimum temperature in Rome, Italy from 2024-01-01 to 2024-01-07?",
        "answered": True,
        "numbers": [min(rome)],
        "mentions": ["Rome"],
    },
    {
        "question": "What was the highest daily precipitation in Madrid, Spain from 2024-06-01 to 2024-06-07?",
        "answered": True,
        "numbers": [max(madrid)],
        "mentions": ["Madrid"],
    },
    {
        "question": "Show a chart of the daily maximum temperature in Berlin, Germany from 2024-03-01 to 2024-03-07.",
        "answered": True,
        "mentions": ["Berlin"],
        "chart": True,
    },
    {
        "question": "What was the highest daily maximum temperature in Paris, France from 2024-07-01 to 2024-07-07?",
        "answered": True,
        "numbers": [max(paris)],
        "mentions": ["Paris"],
    },
    {
        "question": "What was the highest daily precipitation in Bergen, Norway from 2024-10-01 to 2024-10-07?",
        "answered": True,
        "numbers": [max(bergen)],
        "mentions": ["Bergen"],
    },
    {
        "question": "Show a chart of daily precipitation in Tokyo, Japan from 2024-08-01 to 2024-08-07.",
        "answered": True,
        "mentions": ["Tokyo"],
        "chart": True,
    },
    {
        "question": "What was the highest temperature in Birmingham, United Kingdom from 2024-01-01 to 2024-01-03?",
        "answered": True,
        "mentions": ["United Kingdom"],
    },
    {
        "question": "What was the weather in Atlantis, Atlantis from 2024-01-01 to 2024-01-03?",
        "answered": False,
    },
    {
        "question": "What is the average age of people?",
        "answered": False,
    },
]


def check(case: dict, answer) -> list[str]:
    problems = []
    if case["answered"] and answer.tool_calls == 0:
        problems.append("no tool was called")
    if answer.answered != case["answered"]:
        problems.append(f"answered={answer.answered}, expected {case['answered']}")
    values = [row.value for row in answer.rows if isinstance(row.value, float)]
    for number in case.get("numbers", []):
        if not any(abs(value - number) <= 0.15 for value in values):
            problems.append(f"{number:g} is not in the fetched weather")
    text = answer.explanation + " " + " ".join(str(row.value) for row in answer.rows)
    for name in case.get("mentions", []):
        if name not in text:
            problems.append(f"'{name}' is missing")
    if answer.unsupported_numbers:
        problems.append(f"numbers not in the weather: {', '.join(answer.unsupported_numbers)}")
    if case.get("chart") and not answer.chart:
        problems.append("no chart was saved")
    return problems


def main():
    passed = 0
    report = ["# Evaluation\n", "Ten fixed questions. The expected numbers come from the Open-Meteo archive.\n"]
    for number, case in enumerate(cases, start=1):
        answer = asyncio.run(run_request(case["question"]))
        problems = check(case, answer)
        passed += not problems
        print(f"{number:02} {'pass' if not problems else 'fail'}  {case['question'][:70]}")
        for problem in problems:
            print(f"    {problem}")
        report += [
            f"\n## {number}. {case['question']}\n",
            f"\nCheck: {'pass' if not problems else 'fail - ' + '; '.join(problems)}\n",
            f"\n```json\n{answer.model_dump_json(indent=2)}\n```\n",
        ]
    report.insert(2, f"\nResult: {passed}/{len(cases)} passed.\n")
    Path(__file__).with_name("results.md").write_text("".join(report))
    print(f"\n{passed}/{len(cases)} passed. Wrote results.md")


if __name__ == "__main__":
    main()
