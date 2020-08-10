FROM python:latest

ENV APP_DIR /app

RUN mkdir $APP_DIR
WORKDIR $APP_DIR

RUN apt update && apt install -y postgresql libpq-dev python3-dev gcc libglib2.0-0

COPY ./requirements.txt $APP_DIR/
RUN pip install -q -r requirements.txt
