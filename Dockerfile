# Optional bonus: package the project so it runs the same anywhere (using uv).
FROM python:3.11-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen         # install libraries from the lockfile
COPY . .
CMD ["uv", "run", "python", "main.py"]
