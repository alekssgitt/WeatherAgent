# Weather Agent

You can ask this agent about the weather in a city over a range of days. The agent fetches the days from Open-Meteo and can draw a line chart. Built with PydanticAI and a local Llama 3.2 model through Ollama for exam of Machine Learning course at SEA.

## Dependencies

- Python 3.11
- [Ollama](https://ollama.com) with the `llama3.2` model pulled
- all the Python packages in `requirements.txt`

Open-Meteo api is used for the forecast and the archive. It doesnt require an api key so no additional config is required.

## Setup

```bash
git clone <repository-url>
cd DataAnalystAgent
python3.11 -m venv .venv
source .venv/bin/activate
pip i -r requirements.txt

ollama pull llama3.2
ollama serve        
```

The model, the Ollama address, and the instructions are all in the  `agent.yaml`.

## How to run

Type a question into a field and press Ask. The agent will work and later show the explanation, the fetched days, and the chart.

```bash
python app.py
```

The first launch will download the Flet desktop client. If you are on macos and it fails with `CERTIFICATE_VERIFY_FAILED` , run `export SSL_CERT_FILE=$(python -m certifi)` and try starting it again .

If you want to just run it from command line instead:

```bash
python agent.py "What was the highest temperature in Copenhagen, Denmark from 2024-01-01 to 2024-01-07?"
```

## evaluation

```bash   
python evaluation/evaluate.py
```
