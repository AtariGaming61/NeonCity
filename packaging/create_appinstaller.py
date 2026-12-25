"""Generate App Installer metadata for an existing Windows MSIX package."""
import argparse
from pathlib import Path
import re
import xml.etree.ElementTree as ET

NS = "http://schemas.microsoft.com/appx/appinstaller/2021"


def make_appinstaller(name, publisher, version, package_url, installer_url):
    if not re.fullmatch(r"\d+\.\d+\.\d+\.\d+", version):
        raise ValueError("Version must contain four numeric components")
    if any(int(part) > 65535 for part in version.split(".")):
        raise ValueError("Version components must be at most 65535")
    ET.register_namespace("", NS)
    root = ET.Element(f"{{{NS}}}AppInstaller", Version=version, Uri=installer_url)
    ET.SubElement(root, f"{{{NS}}}MainPackage", Name=name, Publisher=publisher,
                  Version=version, ProcessorArchitecture="x64", Uri=package_url)
    settings = ET.SubElement(root, f"{{{NS}}}UpdateSettings")
    ET.SubElement(settings, f"{{{NS}}}OnLaunch", HoursBetweenUpdateChecks="0")
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("name", "publisher", "version", "package-url", "installer-url", "output"):
        parser.add_argument("--" + field, required=True)
    args = parser.parse_args()
    data = make_appinstaller(args.name, args.publisher, args.version,
                            args.package_url, args.installer_url)
    Path(args.output).write_bytes(data)


if __name__ == "__main__":
    main()
