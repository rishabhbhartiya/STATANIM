# statanim + Manim in a container.
#   docker build -t statanim .                           # without LaTeX (small)
#   docker build -t statanim --build-arg WITH_LATEX=1 .  # with LaTeX (typeset formulas)
#   docker run --rm -v "$PWD":/workspace statanim -ql my_scene.py MyScene
FROM python:3.12-slim

ARG WITH_LATEX=0

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential pkg-config ffmpeg libcairo2-dev libpango1.0-dev \
    && if [ "$WITH_LATEX" = "1" ]; then \
        apt-get install -y --no-install-recommends \
            texlive-latex-base texlive-latex-extra texlive-fonts-recommended \
            texlive-science dvisvgm; \
    fi \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/statanim
COPY pyproject.toml setup.py README.md LICENSE ./
COPY statanim ./statanim
RUN pip install --no-cache-dir .

WORKDIR /workspace
ENTRYPOINT ["manim"]
CMD ["--help"]
