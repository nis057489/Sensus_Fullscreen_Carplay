# CarPlay Full for Volvo Sensus

Fullscreen Apple CarPlay for Volvo Sensus infotainment systems, featuring high-frame-rate rendering, instrument cluster navigation and multitouch support.

CarPlay Full extends the existing CarPlay implementation to use the available display area, increasing the resolution from 748 × 480 to 748 × 856 pixels without replacing the head unit's firmware.

<!-- Retain existing screenshots here. -->

## Features

- Fullscreen CarPlay at 748 × 856 resolution.
- Rendering at up to 60 FPS.
- Integration with the Sensus home screen.
- Optional navigation on the digital instrument cluster.
- Multitouch gestures, including pinch-to-zoom.
- Wired and compatible wireless CarPlay connectivity.
- Support for multiple IHU hardware and software generations.
- Available in several languages.

> [!CAUTION]
> CarPlay Full is unofficial third-party software. It is provided without warranty and is used at your own risk. Install and configure the application only while the vehicle is safely parked.

## Compatibility

CarPlay Full requires a Volvo equipped with Sensus, an IHU 3.0, 3.1 or 3.2 head unit, and existing Apple CarPlay functionality.

| Feature | IHU 3.0 | IHU 3.1 / 3.2 |
|---|---|---|
| Fullscreen CarPlay | Supported | Supported |
| Home screen integration | Limited | Supported |
| Instrument cluster navigation | Experimental, up to 15 FPS | Experimental |

Lysview must be uninstalled before using CarPlay Full, as the two applications cannot operate simultaneously.

If your CarPlay software version is not recognised, please open an issue with the identifier displayed by the application and your IHU version.

## Installation

### Homebrew (recommended)

CarPlay Full is available through [Homebrew](https://github.com/aaayd/SPAppstore), a community-maintained application store for Volvo Sensus.

1. Open Homebrew.
2. Install **CarPlay Full**.

To access experimental builds, use:

1. Navigate to **Repositories > Add repository**.
2. Add the following repository:

   ```
   nis057489/SPAppstore-Repo@testing
   ```

### USB installation

Alternatively, [build the installation package](#building-from-source) and install it manually.

1. Format a USB drive as FAT32.
2. Copy the generated `.vbf` package to the root directory.
3. Ensure there are no other `.vbf` files on the drive.
4. Insert the drive and accept the offered Gracenote update.
5. Leave the USB drive connected, lock the vehicle and wait five minutes.
6. Unlock the vehicle and locate CarPlay Full in the application menu.

### First launch

1. Restart the head unit with your iPhone disconnected.
2. Launch CarPlay Full.
3. Configure instrument cluster navigation if prompted.
4. Connect your iPhone.

For subsequent sessions, simply launch CarPlay Full.

## Configuration

Disconnect your iPhone before opening the application settings.

Changes are applied when the phone reconnects.

### Instrument cluster navigation

CarPlay Full can display navigation information from compatible iPhone applications on the vehicle's digital instrument cluster.

This functionality is experimental and may affect CarPlay stability.

To enable it:

1. Enable instrument cluster navigation in CarPlay Full.
2. Navigate to **Settings > My Car > Displays > Driver Display Information**.
3. Select **Show Map**.
4. Reconnect your iPhone.

Available configuration options include:

- Map and turn-by-turn guidance.
- Navigation information placement.
- Estimated arrival time.
- Map zoom.
- Visual borders.

Apple Maps offers the broadest configuration support. Google Maps and Waze may not respect every setting.

Starting navigation through the vehicle's built-in navigation system may terminate the iPhone navigation session.

### Wireless CarPlay adapters

Instrument cluster navigation requires additional compatibility from wireless CarPlay adapters.

The following results apply to IHU 3.2 and CarPlay Full version 0.6.17 or later.

| Adapter | Instrument cluster navigation |
|---|---|
| Carlinkit Mini Ultra 3 | Confirmed working with firmware 26060818.7115.2 |
| Ottocast Mini Cube 3.0 | Community-reported working |
| XUDA 2025 | Not supported |

If you experience connectivity problems, try a wired connection or disable instrument cluster navigation.

#### Report an adapter

Adapters behave differently, and CarPlay Full adjusts to what each one does. If yours does not work well, please [report it](https://github.com/nis057489/Sensus_Fullscreen_Carplay/issues/new?template=adapter.yml):

1. On an IHU 3.2, turn on **Map on the driver display** in the settings, then connect through the adapter once. The map does not have to appear.
2. Unplug the adapter, open the settings again and tap **Report an adapter**.
3. Take a photo of that page, then scan its code to open the form.
4. Add the logs, as described under [Reporting issues](#reporting-issues).

An IHU 3.0 cannot read what the adapter is, so the logs matter most there. The page shows the model and versions that the adapter reports, never its name or address. The [technical documentation](https://github.com/nis057489/Sensus-CarPlay-Core/blob/main/docs/adapters.md) explains how adapters are handled.

### Multitouch

Enable two-finger gestures to use pinch-to-zoom in compatible applications.

Apple Maps requires iOS 26 for this functionality.

### Localisation

CarPlay Full is available in several languages, see [`qml/lang`](qml/lang). It follows the language configured in Homebrew or the language reported by the head unit, and is in English if it has no translation for it.

Translation contributions are welcome: see [translating](docs/translating.md).

## Architecture

CarPlay Full separates the application interface from its underlying CarPlay integration layer.

```mermaid
flowchart TD
    A[iPhone] <-->|CarPlay| B[Sensus CarPlay subsystem]
    B <--> C[CarPlay Core]
    C <--> D[CarPlay Full application]
    D --> E[Centre display]
    C --> F[Digital instrument cluster]
```

### Application layer

This repository contains the application interface, configuration, localisation, packaging and application-level tests.

| Directory | Purpose |
|---|---|
| `qml/` | Application interface and settings |
| `carplay-core/` | Shared CarPlay integration library |
| `tests/` | Automated application tests |
| `tools/` | Development and localisation utilities |
| `docs/` | Project documentation |
| `.github/` | Continuous integration workflows |

### CarPlay Core

The underlying integration is maintained separately in
[Sensus CarPlay Core](https://github.com/nis057489/Sensus-CarPlay-Core).

The core handles:

- CarPlay session management.
- Runtime compatibility detection.
- Display resolution and frame-rate configuration.
- Video stream processing.
- Touch event handling.
- Instrument cluster integration.
- Hardware-generation-specific behaviour.

The implementation extends the existing Sensus CarPlay subsystem rather than replacing it. Unknown CarPlay software builds are detected before runtime modifications are attempted.

For a detailed engineering explanation, see
[How it works](https://github.com/nis057489/Sensus-CarPlay-Core/blob/main/docs/how-it-works.md).

## Building from source

### Requirements

- Python 3.9 or newer
- Git
- Zig toolchain, provided through the `ziglang` Python package
- Pillow

Clone the repository, including its submodules:

```bash
git clone --recurse-submodules \
  https://github.com/nis057489/Sensus_Fullscreen_Carplay.git

cd Sensus_Fullscreen_Carplay
pip install ziglang pillow
```

### Build the installation package

```bash
python carplay-core/build.py --app . usb AA
```

The generated installation package is available in:

```
build/usb/
```

The two-letter identifier represents the package version. Increment it for subsequent installations, for example `AB` or `AC`.

An alternative part number can be specified when required:

```bash
python carplay-core/build.py --app . usb AA 32218469
```

## Testing

CarPlay Full includes automated tests covering application behaviour, localisation and platform compatibility.

Install the required testing dependencies:

```bash
pip install "unicorn>=2"
```

Build the application for the supported test configurations:

```bash
python carplay-core/build.py --app .
python carplay-core/build.py --app . --fake30
```

Run the test suite:

```bash
python tools/translations.py
python tests/test_languages.py
python tests/test_page.py
python tests/unit.py
```

Application interface tests use the head unit's Qt 5.1.0 environment.

See the [CI configuration](.github/workflows/) for additional dependencies and the automated build and test process.

## Troubleshooting

| Problem | Recommended action |
|---|---|
| CarPlay does not fill the screen | Reconnect your iPhone. Repeat the first-launch procedure if necessary. |
| Instrument cluster navigation disappears | Verify that the feature is enabled and reconnect your iPhone. |
| Touch gestures do not respond | Disable multitouch and reconnect. |
| The original CarPlay interface is blank | Close CarPlay Full before using the original interface. |
| Installation reports a newer version | Rebuild using a higher package version identifier. |
| Wireless CarPlay is unstable | Try a wired connection or disable instrument cluster navigation. |

Restarting the head unit without launching CarPlay Full restores the original CarPlay behaviour.

### Reporting issues

Please include the following information when submitting a bug report:

- Vehicle model and model year.
- IHU hardware version.
- CarPlay Full version.
- iPhone model and iOS version.
- Wireless adapter model, if applicable.
- Steps to reproduce the issue.
- Relevant application logs.

To export diagnostic logs, create a directory named `CarPlay-logs` on a USB drive and insert it into the vehicle.

The application exports its three most recent logs. No diagnostic information is transmitted automatically.

## Contributing

Community contributions are welcome, particularly in the following areas:

- Compatibility with additional Sensus software versions.
- Hardware compatibility testing.
- Wireless CarPlay adapter testing.
- Performance and reliability improvements.
- Localisation.
- Documentation.

For significant changes, please open an issue before submitting a pull request.

## Acknowledgements

CarPlay Full originated from [Lysview](https://github.com/Lystic317/lysviewv2.0) by Zephyre195 and builds upon the work of the Sensus homebrew community.

Special thanks to:

- **mazzarin** — IHU 3.0 compatibility and [Sensus applications](https://github.com/mazzarin/sensus-apps).
- **ppftt** — Wireless adapter navigation compatibility.
- **aaayd** — [SPAppstore](https://github.com/aaayd/SPAppstore) and packaging tools.
- **OpenIHU contributors** — [OpenIHU](https://github.com/x119/OpenIHU).
- **Saki** — [sensus-capture](https://github.com/sls13n/sensus-capture).
- **madboydwg** — [vbf-usb-pack](https://github.com/madboydwg/vbf-usb-pack).

AI-assisted software development was used extensively throughout the project.

Thank you to the Volvo owners and community contributors who provide compatibility reports, testing and feedback.

## Star History

<a href="https://www.star-history.com/?repos=nis057489%2Fsensus-carplay-fullscreen&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=nis057489/sensus-carplay-fullscreen&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=nis057489/sensus-carplay-fullscreen&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=nis057489/sensus-carplay-fullscreen&type=date&legend=top-left" />
 </picture>
</a>

## Licence

CarPlay Full is licensed under the [GNU General Public License v2.0](LICENSE).

Third-party components may be subject to separate licensing terms. See [NOTICE.txt](NOTICE.txt) for details.

## Disclaimer

CarPlay Full is an independent community project. It is not affiliated with, endorsed by or supported by Volvo Cars or Apple.

This repository contains no proprietary Volvo firmware.
