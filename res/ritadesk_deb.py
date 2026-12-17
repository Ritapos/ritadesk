"""Apply the RitaDesk install identity to the staged Flutter Debian package."""

import sys
from pathlib import Path


def brand_package(root):
    share = root / "usr/share"
    app = share / "ritadesk"
    (share / "rustdesk").rename(app)
    (app / "rustdesk").rename(app / "ritadesk")

    # The Flutter bundle keeps its upstream library names and method channels.
    for directory, name in (
        (app / "files/systemd", "rustdesk.service"),
        (share / "applications", "rustdesk.desktop"),
        (share / "applications", "rustdesk-link.desktop"),
    ):
        target = directory / name
        text = target.read_text().replace("RustDesk", "RitaDesk").replace("rustdesk", "ritadesk")
        target.write_text(text)
        target.rename(directory / name.replace("rustdesk", "ritadesk"))

    (share / "icons/hicolor/256x256/apps/rustdesk.png").rename(
        share / "icons/hicolor/256x256/apps/ritadesk.png"
    )
    (share / "icons/hicolor/scalable/apps/rustdesk.svg").unlink()

    metadata = root / "DEBIAN"
    for name in ("preinst", "postinst", "prerm", "postrm"):
        script = metadata / name
        text = script.read_text().replace("rustdesk", "ritadesk")
        # The upstream preinstall removes a legacy Sciter file shared with other apps.
        script.write_text(text.replace("      rm -rf /usr/bin/libsciter-gtk.so\n", ""))

    control = metadata / "control"
    text = control.read_text().replace("Package: rustdesk\n", "Package: ritadesk\n")
    text = text.replace("Homepage: https://rustdesk.com", "Homepage: https://github.com/Ritapos/ritadesk")
    text = text.replace("Description: A remote control software.", "Description: RitaDesk remote support by RitaPOS")
    control.write_text(text)


if __name__ == "__main__":
    brand_package(Path(sys.argv[1]))
