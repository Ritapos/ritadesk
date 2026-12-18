FROM debian:bookworm-slim@sha256:734a72b3d6142a71993b4bc580ca01d8ca687f77a2c422d96a961d3376b179bc
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates xvfb openbox x11-utils x11-xserver-utils xdotool xterm imagemagick procps dbus-x11 libayatana-appindicator3-1 libegl1 libgl1 at-spi2-core libgtk-3-0 libxcb-randr0 libxcb-shape0 libxcb-xfixes0 libxdo3 libxfixes3 libasound2 libpam0g libgstreamer1.0-0 libgstreamer-plugins-base1.0-0 libpulse0 libx11-xcb1 libgbm1 libgl1-mesa-dri fonts-dejavu-core python3-tk && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 -s /bin/bash rd && rm -f /etc/machine-id /var/lib/dbus/machine-id
COPY --chmod=755 loginctl /usr/local/bin/loginctl
