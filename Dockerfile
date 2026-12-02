
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

# システムパッケージ
RUN apt-get update && apt-get install -y --no-install-recommends \
    locales \
    git \
    wget \
    bzip2 \
    build-essential \
    gfortran \
    libopenblas-dev \
    liblapack-dev \
    pkg-config \
    libgeos-dev \
    meson \
    nodejs \
    npm \
    time \
    && echo "en_US.UTF-8 UTF-8" > /etc/locale.gen \
    && locale-gen en_US.UTF-8 \
    && rm -rf /var/lib/apt/lists/*

# Locale
ENV LANG=en_US.UTF-8
ENV LC_ALL=en_US.UTF-8

# PyPy
ARG PYPY_VERSION=3.11-v7.3.20
WORKDIR /tmp

RUN wget "https://downloads.python.org/pypy/pypy${PYPY_VERSION}-linux64.tar.bz2" \
    && tar -xjf "pypy${PYPY_VERSION}-linux64.tar.bz2" \
    && mv "pypy${PYPY_VERSION}-linux64" /opt/pypy \
    && rm "pypy${PYPY_VERSION}-linux64.tar.bz2"

ENV PATH="/opt/pypy/bin:${PATH}"

# pip
RUN pypy3 -m ensurepip \
    && pypy3 -m pip install --upgrade pip

# online-judge-tools (oj)
RUN pypy3 -m pip install --break-system-packages online-judge-tools

# AtCoder指定ライブラリ
RUN pypy3 -m pip install --break-system-packages \
    numpy==2.3.2 \
    scipy==1.15.3 \
    networkx==3.5 \
    sympy==1.14.0 \
    sortedcontainers==2.4.0 \
    more-itertools==10.7.0 \
    shapely==2.1.1 \
    bitarray==3.6.0 \
    PuLP==3.2.2 \
    mpmath==1.3.0 \
    pandas==2.3.1 \
    z3-solver==4.15.1.0 \
    scikit-learn==1.7.1 \
    cppyy==3.5.0 \
    acl-cpp-python==0.6.2 \
    aclogin==0.2.1 \
    git+https://github.com/not522/ac-library-python@27fdbb71cd0d566bdeb12746db59c9d908c6b5d5

# AtCoder CLI (acc)
RUN npm install --global atcoder-cli

# フォーマッターとしてruffを使用
RUN python -m pip install --no-cache-dir ruff

# ojのupgrade
RUN python -m pip install --no-cache-dir --upgrade \
    online-judge-tools \
    online-judge-api-client
