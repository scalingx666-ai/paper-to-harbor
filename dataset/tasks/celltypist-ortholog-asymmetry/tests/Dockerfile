FROM python:3.12-slim
RUN pip install --no-cache-dir pandas==2.2.3
COPY . /tests
RUN chmod +x /tests/test.sh
