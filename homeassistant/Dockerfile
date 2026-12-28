# Application Home Assistant de Flight display. Le code est celui du projet, sans copie séparée :
#  - installation depuis GitHub : l'étiquette vX.Y.Z qui correspond à la version de config.yaml est téléchargée ;
#  - essai local : homeassistant/local_build.sh place le code du dossier de travail dans app/, qui est alors utilisé.
FROM ghcr.io/home-assistant/base-python:3.14-alpine3.24

COPY requirements.txt /tmp/requirements.txt
RUN apk add --no-cache font-dejavu \
    && pip install --no-cache-dir --only-binary :all: -r /tmp/requirements.txt

ARG BUILD_VERSION
COPY . /ctx
RUN set -e; mkdir -p /app; \
    if [ -d /ctx/app ]; then cp -r /ctx/app/. /app/; \
    else wget -qO /tmp/src.tar.gz "https://github.com/arcalulu/flightdisplay/archive/refs/tags/v${BUILD_VERSION%%-*}.tar.gz"; \
         tar -xzf /tmp/src.tar.gz -C /app --strip-components=1; rm /tmp/src.tar.gz; fi; \
    rm -rf /ctx /app/docs /app/homeassistant /app/install.sh; \
    python3 -m compileall -q /app; test -f /app/webadmin_ha.py

ENV FLIGHTDISPLAY_HA=1 \
    FLIGHTDISPLAY_VERSION=${BUILD_VERSION} \
    PYTHONUNBUFFERED=1

LABEL io.hass.version="${BUILD_VERSION}" io.hass.type="app" io.hass.arch="aarch64|amd64"

# Un seul programme, qui lance lui-même le suivi des avions : le système s6 de l'image de base n'est pas nécessaire
WORKDIR /app
ENTRYPOINT []
CMD ["python3", "/app/webadmin.py"]
