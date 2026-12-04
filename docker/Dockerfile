FROM scratch
COPY runtime/ /
ENV PATH=/experiment/tools:/experiment/bin:/usr/bin:/bin LC_ALL=C PYTHONHOME=/usr PYTHONDONTWRITEBYTECODE=1
WORKDIR /experiment
COPY bin/ bin/
COPY workload/ workload/
COPY tools/ tools/
COPY scripts/ scripts/
CMD ["./scripts/run_all.sh"]
