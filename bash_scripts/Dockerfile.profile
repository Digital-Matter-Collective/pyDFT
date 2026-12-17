FROM python:3.14-slim

RUN apt-get update \
    && apt-get install --yes --no-install-recommends bash graphviz \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/pydft-requirements.txt
COPY requirements_profiling.txt /tmp/pydft-profiling-requirements.txt
RUN python -m pip install \
    --disable-pip-version-check \
    --no-cache-dir \
    --requirement /tmp/pydft-requirements.txt \
    --requirement /tmp/pydft-profiling-requirements.txt

WORKDIR /workspace
