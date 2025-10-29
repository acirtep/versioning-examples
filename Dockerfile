FROM python:3.13-bullseye

RUN apt-get update && \
      apt-get -y install libfaketime

#RUN apt-get update && \
#    apt-get install -y temurin-21-jdk && \
#    apt-get clean && rm -rf /var/lib/apt/lists/*
#
## Set JAVA_HOME and update PATH
#ENV JAVA_HOME=/usr/lib/jvm/temurin-21-jdk
#ENV PATH="$JAVA_HOME/bin:${PATH}"

RUN pip install uv

ENV UV_COMPILE_BYTECODE=1

ENV UV_LINK_MODE=copy

ENV UV_PROJECT_ENVIRONMENT="/usr/local/"

WORKDIR /app
RUN mkdir data
RUN mkdir data/in_raw
RUN mkdir data/out_ducklake

ADD pyproject.toml .
ADD uv.lock .

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project --no-dev

ADD versioning_examples ./versioning_examples