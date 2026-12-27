FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
WORKDIR /opt/veritas
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY backend/requirements.txt .
RUN --mount=type=secret,id=ca,target=/tmp/ca.pem if [ -f /tmp/ca.pem ]; then export PIP_CERT=/tmp/ca.pem; fi; python -m pip install --no-cache-dir -r requirements.txt
COPY --chmod=755 . .
USER 10001:10001
EXPOSE 3000
CMD ["python","-m","uvicorn","backend.main:app","--host","0.0.0.0","--port","3000","--no-proxy-headers"]
