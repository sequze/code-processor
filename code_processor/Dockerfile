FROM python:3.13

RUN apt-get update && apt-get install -y docker.io gcc clang && rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip wheel "poetry"

COPY pyproject.toml poetry.lock ./

RUN poetry config virtualenvs.create false

RUN poetry install --no-root

COPY . .

WORKDIR /src

CMD ["python", "main.py"]