FROM docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db
ENV PYTHONUNBUFFERED=1

ARG APT_MIRROR="mirrors.tuna.tsinghua.edu.cn"
RUN if [ -n "$APT_MIRROR" ]; then sed -i "s|deb.debian.org|$APT_MIRROR|g" /etc/apt/sources.list.d/debian.sources /etc/apt/sources.list 2>/dev/null || true; fi \
    && apt-get update && apt-get install -y --no-install-recommends curl git ca-certificates libatomic1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/mll-lab-nu/efe:videogamebench-files-0.1.0@sha256:d4490c37dc62f06714e87cd5345306055e8b6d481bf775c434fe9dace7737258 /requirements.txt /srv/requirements.txt
ARG PIP_INDEX_URL="https://pypi.tuna.tsinghua.edu.cn/simple"
RUN pip install --no-cache-dir --no-deps -r /srv/requirements.txt ${PIP_INDEX_URL:+-i ${PIP_INDEX_URL}}
ARG PLAYWRIGHT_DOWNLOAD_HOST="https://npmmirror.com/mirrors/playwright"
RUN PLAYWRIGHT_DOWNLOAD_HOST="${PLAYWRIGHT_DOWNLOAD_HOST}" python3 -m playwright install --with-deps chromium

# js-dos runtime (emulators included) served from the simulator, not a CDN.
RUN mkdir -p /srv/vendor/js-dos/emulators && cd /tmp     && curl -fsSL -o js-dos.tgz https://registry.npmmirror.com/js-dos/-/js-dos-8.3.14.tgz     && tar -xzf js-dos.tgz     && cp package/dist/js-dos.js package/dist/js-dos.css /srv/vendor/js-dos/     && cp package/dist/emulators/emulators.js package/dist/emulators/wdosbox.js           package/dist/emulators/wdosbox.wasm package/dist/emulators/wdosbox-x.js           package/dist/emulators/wdosbox-x.wasm package/dist/emulators/wlibzip.js           package/dist/emulators/wlibzip.wasm /srv/vendor/js-dos/emulators/     && rm -rf /tmp/package /tmp/js-dos.tgz

# Game pack and checkpoint images from the pinned benchmark sources (not committed here).
RUN mkdir -p /srv/checkpoints \
    && curl -fsSL -o /srv/game.jsdos https://cdn.dos.zone/custom/dos/incredible-machine.jsdos \
    && curl -fsSL -o /srv/checkpoints/1.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/1.png \
        && curl -fsSL -o /srv/checkpoints/2.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/2.png \
        && curl -fsSL -o /srv/checkpoints/3.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/3.png \
        && curl -fsSL -o /srv/checkpoints/4.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/4.png \
        && curl -fsSL -o /srv/checkpoints/5.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/5.png \
        && curl -fsSL -o /srv/checkpoints/6.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/6.png \
        && curl -fsSL -o /srv/checkpoints/7.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/7.png \
        && curl -fsSL -o /srv/checkpoints/8.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/8.png \
        && curl -fsSL -o /srv/checkpoints/9.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/9.png \
        && curl -fsSL -o /srv/checkpoints/10.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/10.png \
        && curl -fsSL -o /srv/checkpoints/11.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/11.png \
        && curl -fsSL -o /srv/checkpoints/12.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/12.png \
        && curl -fsSL -o /srv/checkpoints/13.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/13.png \
        && curl -fsSL -o /srv/checkpoints/87.png https://raw.githubusercontent.com/alexzhang13/videogamebench/faab53179cb4babdd102f35cb83c24a5f2c29d05/configs/incredible-machine/checkpoints/87.png

COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /server.py /srv/server.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /reducers.py /srv/reducers.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /config_schema.py /srv/config_schema.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /contracts.py /srv/contracts.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /encoding.py /srv/encoding.py
COPY --from=ghcr.io/mll-lab-nu/efe:game-files-0.6.0@sha256:bfb708928954d5cc194a614ab772a65b1e56f381b49dfeb2227c3d609e5f2ecc /recording.py /srv/recording.py
COPY --from=ghcr.io/mll-lab-nu/efe:videogamebench-files-0.1.0@sha256:d4490c37dc62f06714e87cd5345306055e8b6d481bf775c434fe9dace7737258 /adapter.py /srv/adapter.py
COPY --from=ghcr.io/mll-lab-nu/efe:videogamebench-files-0.1.0@sha256:d4490c37dc62f06714e87cd5345306055e8b6d481bf775c434fe9dace7737258 /instance_schema.py /srv/instance_schema.py
COPY instance.json /srv/instance.json
WORKDIR /srv
CMD ["python3", "/srv/server.py"]
