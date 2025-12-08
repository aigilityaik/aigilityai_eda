# ---- Base (parameterized) ----
ARG 3.9-slim=3.11
FROM python:3.11-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /usr/src/app

# ---- System deps for wkhtmltopdf + Xvfb + fonts (Bookworm-safe) ----
# Note: use runtime libs (libjpeg62-turbo, libpng16-16) instead of *-dev
# Added retry logic for network issues
RUN set -eux; \
    for i in 1 2 3; do \
        apt-get update && break || { \
            echo "apt-get update failed, attempt $i/3"; \
            sleep 5; \
        }; \
    done; \
    apt-get install -y --no-install-recommends \
        wkhtmltopdf \
        xvfb \
        xauth \
        fontconfig \
        libfreetype6 \
        libjpeg62-turbo \
        libpng16-16 \
        libx11-6 \
        libxcb1 \
        libxext6 \
        libxrender1 \
        xfonts-75dpi \
        xfonts-base \
        fonts-dejavu \
    || { \
        echo "Package installation failed, retrying with cache cleanup..."; \
        apt-get clean; \
        rm -rf /var/lib/apt/lists/*; \
        apt-get update; \
        apt-get install -y --no-install-recommends \
            wkhtmltopdf xvfb xauth fontconfig libfreetype6 \
            libjpeg62-turbo libpng16-16 libx11-6 libxcb1 \
            libxext6 libxrender1 xfonts-75dpi xfonts-base \
            fonts-dejavu; \
    }; \
    rm -rf /var/lib/apt/lists/*

# ---- Python deps first (better caching) ----
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---- App code ----
COPY . .

# ---- Wrapper so wkhtmltopdf runs headless under Xvfb ----
RUN printf '#!/bin/sh\nexec xvfb-run -a wkhtmltopdf "$@"\n' > /usr/local/bin/wkhtmltopdf.sh \
 && chmod +x /usr/local/bin/wkhtmltopdf.sh \
 && ln -sf /usr/local/bin/wkhtmltopdf.sh /usr/local/bin/wkhtmltopdf

# ---- Port (keeps your placeholder) ----
ARG 5000=5000
ENV PORT=5000
EXPOSE 5000

# ---- Entrypoint ----
CMD ["python", "app.py"]
