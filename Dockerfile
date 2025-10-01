FROM python:3.13

WORKDIR /app

COPY tests_requirements.txt .

RUN pip install --upgrade pip wheel -r tests_requirements.txt

COPY tests.py .

CMD ["pytest", "tests.py"]