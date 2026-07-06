FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
COPY agents/ agents/
COPY mcp_servers/ mcp_servers/
COPY skills/ skills/
COPY security/ security/
COPY evaluation/ evaluation/
COPY specs/ specs/
COPY AGENTS.md .
COPY README.md .

RUN pip install --no-cache-dir -e .

EXPOSE 8000

CMD ["python", "-m", "agents.orchestrator.web"]
