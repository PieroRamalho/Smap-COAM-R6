FROM python:3.14.2-slim
WORKDIR /research
COPY requirements.txt /tmp/requirements.txt
RUN python -m pip install --disable-pip-version-check --no-cache-dir -r /tmp/requirements.txt
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    git texlive-xetex texlive-latex-extra texlive-fonts-recommended lmodern poppler-utils
ENV PYTHONUTF8=1 MPLBACKEND=Agg
