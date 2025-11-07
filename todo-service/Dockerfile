FROM python:3.11-alpine
LABEL maintainer="vedantpatil.w.1@gmail.com"

ENV PUTHONUNBUFFERED 1

COPY ./requirements.txt /tmp/requirements.txt
COPY ./requirements.dev.txt /tmp/requirements.dev.txt
COPY ./src /src
COPY ./alembic.ini /src/alembic.ini
COPY ./alembic /src/alembic
WORKDIR /src
EXPOSE 8000

ARG DEV=false
RUN python -m venv /py && \
    /py/bin/pip install --upgrade pip && \
    /py/bin/pip install --no-cache-dir -r /tmp/requirements.txt && \
    if [ $DEV = "true" ]; \
        then /py/bin/pip install --no-cache-dir -r /tmp/requirements.dev.txt ; \
    fi && \
    rm -rf /tmp && \
    adduser \
        --disabled-password \
        --no-create-home \
        app-user

ENV PATH="/py/bin:$PATH"
ENV ALEMBIC_CONFIG=/src/alembic.ini

USER app-user

HEALTHCHECK CMD curl --fail http://localhost:8000/health || exit 1


