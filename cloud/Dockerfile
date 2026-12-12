FROM nvidia/cuda:12.4.1-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV NVIDIA_DRIVER_CAPABILITIES=compute,utility,graphics
ENV BLENDER_VERSION=5.3.1
ENV BLENDER_MAJOR=5.3

# Install minimal Linux headless GL/Wayland/X11 libs, FFmpeg, curl, rclone
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl xz-utils unzip ffmpeg \
    libxi6 libxxf86vm1 libxfixes3 libxrender1 libxcursor1 libxrandr2 libxinerama1 \
    libgl1 libglu1-mesa libopengl0 libegl1 \
    libwayland-client0 libwayland-cursor0 libwayland-egl1 \
    libsm6 libxext6 libgomp1 libxkbcommon0 libdbus-1-3 libfontconfig1 \
    && rm -rf /var/lib/apt/lists/*

# Install rclone for fast $0-egress Cloudflare R2 transfers
RUN curl -fsSL https://rclone.org/install.sh | bash

# Install official Blender 5.3 headless Linux tarball
RUN curl -fsSL "https://download.blender.org/release/Blender${BLENDER_MAJOR}/blender-${BLENDER_VERSION}-linux-x64.tar.xz" \
    -o /tmp/blender.tar.xz \
    && mkdir -p /opt/blender \
    && tar -xf /tmp/blender.tar.xz -C /opt/blender --strip-components=1 \
    && ln -s /opt/blender/blender /usr/local/bin/blender \
    && rm /tmp/blender.tar.xz

WORKDIR /app
COPY cloud/render_job.py /app/render_job.py
COPY cloud/entrypoint.sh /app/entrypoint.sh
RUN sed -i 's/\r$//' /app/entrypoint.sh && chmod +x /app/entrypoint.sh

ENTRYPOINT ["/app/entrypoint.sh"]
