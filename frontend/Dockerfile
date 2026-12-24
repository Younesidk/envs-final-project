# The image of the frontend: it builds the screens, then serves them.
# `docker compose up` builds it, from the frontend folder.
FROM oven/bun:1.4.2-slim

WORKDIR /app/frontend

# The libraries come first: Docker keeps them, so a change in the code rebuilds quickly.
COPY package.json bun.lock bunfig.toml ./
RUN bun install --frozen-lockfile

COPY . .
RUN bun run build

# 0.0.0.0 means "answer from outside the container". docker-compose.yml still keeps the
# port closed to the network.
CMD ["bunx", "--bun", "vite", "preview", "--host", "0.0.0.0"]
