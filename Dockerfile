FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY substrate_memory ./substrate_memory
RUN pip install --no-cache-dir '.[postgres]'
ENV PORT=8000
EXPOSE 8000
CMD ["python", "-m", "substrate_memory.remote"]
