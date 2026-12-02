FROM scratch
COPY runtime/ /
ENV PATH=/experiment/tools:/usr/bin:/bin LC_ALL=C PYTHONHOME=/usr
WORKDIR /experiment
COPY bin bin
COPY tools tools
COPY workload workload
COPY profile profile
COPY gdb gdb
COPY scripts scripts
COPY expected expected
COPY manifest.sha256 runtime-installed.sha256 ./
CMD ["/bin/bash"]
