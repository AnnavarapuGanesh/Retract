FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
WORKDIR /app
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip python -m pip install --require-hashes -r requirements.txt
COPY . .
RUN chmod 644 *.py migrations/*.py migrations/versions/*.py
