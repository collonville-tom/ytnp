FROM python:3.14-slim-trixie

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /usr/src/channel_manager

COPY requirements.txt /usr/src/channel_manager/requirements.txt
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r /usr/src/channel_manager/requirements.txt

COPY ytnp_proj /usr/src/channel_manager/ytnp_proj
COPY channels_app /usr/src/channel_manager/channels_app
COPY manage.py /usr/src/channel_manager/manage.py
COPY entrypoint.sh /usr/src/channel_manager/entrypoint.sh

RUN chmod +x /usr/src/channel_manager/entrypoint.sh

EXPOSE 8000

CMD ["./entrypoint.sh"]
