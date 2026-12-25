# App Installer metadata

The ZIP distribution remains available. App Installer updates require an
installed MSIX package and a matching App Installer file hosted online.
This repository currently provides the metadata generator only.

For an existing x64 MSIX, use its package identity, publisher and four-part
version when generating the metadata.

```powershell
python packaging/create_appinstaller.py --name "NeonCity.Game" --publisher "CN=Example" --version "0.1.2.0" --package-url "https://example.com/NeonCity.msix" --installer-url "https://example.com/NeonCity.appinstaller" --output NeonCity.appinstaller
```

Replace the example values with the actual package identity and published URLs.
The generated file requests an update check on launch. Players must initially
install through the published App Installer file for this update flow.
