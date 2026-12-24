# The image of the API (FastAPI). `docker compose up` builds it, from the project folder.
#
# It holds the API only. Steps 2, 3, 4 and 6 run on your computer with `start.py`: they
# need the tone model, which would make this image several gigabytes larger.
FROM python:3.12-slim

RUN pip install --no-cache-dir uv==0.12.18

WORKDIR /app

# The libraries come first: Docker keeps them, so a change in the code rebuilds quickly.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

COPY config config
COPY backend backend

# 0.0.0.0 means "answer the other containers too". docker-compose.yml still keeps the port
# closed to the network.
CMD ["uv", "run", "--no-sync", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
