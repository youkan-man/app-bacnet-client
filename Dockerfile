FROM python:3.13-slim AS build
WORKDIR /build
COPY pyproject.toml README.md ./
COPY bacnet_client ./bacnet_client
RUN python -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir .

FROM python:3.13-slim
RUN groupadd --gid 10001 workbench \
    && useradd --uid 10001 --gid 10001 --no-create-home workbench \
    && mkdir -p /var/lib/bacnet && chown 10001:10001 /var/lib/bacnet
COPY --from=build /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
    WORKBENCH_STATE_DIR=/var/lib/bacnet \
    WORKBENCH_HOST=127.0.0.1 WORKBENCH_PORT=8081 \
    BACNET_ROLE=client
USER 10001:10001
EXPOSE 8081/tcp 47809/udp
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import os,urllib.request;urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('WORKBENCH_PORT','8081')+'/health',timeout=2)"
CMD ["bacnet-client"]
