FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
COPY examples ./examples

ENV PYTHONPATH=/app/src
RUN useradd --create-home civic
USER civic

ENTRYPOINT ["python", "-m", "civicaccess.cli"]
CMD ["--path", "examples/accessible_portal.html", "--format", "table"]
