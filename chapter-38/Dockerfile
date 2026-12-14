FROM python:3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/chapter-37
COPY chapter-37/requirements.txt /app/requirements.txt
RUN python -m pip install --disable-pip-version-check --no-cache-dir --require-hashes -r /app/requirements.txt
COPY projects/inbox/inbox.py projects/inbox/training.csv /app/projects/inbox/
COPY chapter-37/shop37.py chapter-37/server37.py chapter-37/shops.json chapter-37/index.html chapter-37/shop.js chapter-37/shop.css /app/chapter-37/
COPY chapter-38/ops38.py /app/chapter-38/
RUN mkdir /state && chown 10001:10001 /state
USER 10001:10001
WORKDIR /state
CMD ["python","/app/chapter-38/ops38.py","worker"]
