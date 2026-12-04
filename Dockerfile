FROM registry.access.redhat.com/ubi10/nodejs-24-minimal:10.3-1796253090

# Runtime requirements and usage documentation
LABEL description="RHDH Dynamic Plugin Factory - Build and package Backstage plugins" \
      usage="podman run --rm -it --device /dev/fuse -v ./config:/config:z -v ./source:/source:z -v ./outputs:/outputs:z IMAGE_NAME" \
      io.podman.annotations.device="/dev/fuse" \
      io.podman.annotations.cap-add="SYS_ADMIN"

# NOSONAR -- root required for buildah/fuse-overlayfs operations
USER 0

WORKDIR /app

# Install system dependencies and corepack
RUN npm install -g corepack \
  && microdnf update -y \
  && microdnf install -y --nodocs \
  --setopt=install_weak_deps=0 \
  --setopt=tsflags=nodocs \
  python3 git-core patch python3-pip make g++ zlib-devel \
  brotli-devel openssl-devel buildah skopeo bash patch jq fuse-overlayfs \
  && microdnf clean all

ENV PYTHON=/usr/bin/python3

COPY requirements.txt .

# Install Python Dependencies
RUN python3 -m pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY scripts/ ./scripts/
COPY resources/ ./resources/
COPY default.env .
COPY LICENSE .

RUN mkdir -p /workspace /outputs /config

# Keep nested Buildah's build-context scratch data off the container root filesystem.
VOLUME ["/var/tmp"]

ENTRYPOINT ["python3", "-m", "src.rhdh_dynamic_plugin_factory"]
