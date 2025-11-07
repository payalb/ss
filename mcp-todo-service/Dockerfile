FROM python:3.11-alpine
LABEL maintainer="vedantpatil.w.1@gmail.com"

ENV PUTHONUNBUFFERED 1

WORKDIR /src

COPY ./requirements.txt /tmp/requirements.txt
COPY ./src /src

ARG DEV=false
RUN python -m venv /py && \
    /py/bin/pip install --upgrade pip && \
    /py/bin/pip install --no-cache-dir -r /tmp/requirements.txt && \
    rm -rf /tmp && \
    adduser \
        --disabled-password \
        --no-create-home \
        app-user

ENV PATH="/py/bin:$PATH"

USER app-user

EXPOSE 8765

CMD ["python", "-m", "src.server"]


