# CarPlay Full

Apple CarPlay in full view on Volvo's Sensus head unit: 748 × 856 pixels instead of the car's own 748 × 480.

* Open the app and CarPlay fills the screen. The home button puts it in a tile on the home screen.
* Up to 60 pictures a second.
* Optional: the iPhone's map on the driver display.
* Optional: pinch to zoom.

| Settings | DIM Settings | Tile on the home screen |
|---|---|---|
| ![Switches for the map on the driver display and for two fingers](docs/settings.png) | ![Choices for the map, the next turn, the border, the time of arrival and the zoom](docs/map-settings.png) | ![Connect the iPhone, and a button to the settings](docs/tile.png) |

> [!CAUTION]
> This is unofficial software for your car's head unit. It comes with no warranty, and you use it at your own risk.

## What you need

* A Volvo with an **IHU 3.0, 3.1 or 3.2** and CarPlay enabled.
* **Lysview uninstalled.** Only one of the two can run.

If the app says it doesn't know your car's CarPlay program, [open an issue](https://github.com/nis057489/Sensus_Fullscreen_Carplay/issues) with the line of numbers it shows, or a photo of it, and your IHU version.

## Install

**With [Homebrew](https://github.com/aaayd/SPAppstore)**, the app store for these head units: open **Repositories**, **Add repository**, and enter `nis057489/SPAppstore-Repo`. Then install **CarPlay Full**. For test versions, enter `nis057489/SPAppstore-Repo@testing`.

**From a USB stick:** [build the file](#build-it-yourself), then:

1. Copy the `.vbf` file to the top folder of a FAT32 stick. It must be the only `.vbf` there.
2. Plug the stick into the car and install the **Gracenote** update it offers. That is this app.
3. Leave the stick in, lock the car and wait 5 minutes.
4. Unlock the car. **CarPlay Full** is now among your apps.

## First start

1. Restart the head unit with the iPhone unplugged.
2. Open **CarPlay Full**. On an IHU 3.1 or 3.2 it asks whether you want the [map on the driver display](#map-on-the-driver-display).
3. Connect the iPhone.

After that, just open the app.

## Settings

Unplug the iPhone and open the app. If it is in its tile, tap **Map and two fingers** there. Changes take effect when you connect the iPhone again.

### Language

CarPlay Full is in English, German, Polish and Chinese. It follows the language chosen in Homebrew under **Settings > Language**, or else the one the car reports. Corrections and new languages are welcome: see [translating](docs/translating.md).

| Deutsch | Polski | 简体中文 | 繁體中文 |
|---|---|---|---|
| ![The settings in German](docs/settings-de.png) | ![The settings in Polish](docs/settings-pl.png) | ![The settings in Simplified Chinese](docs/settings-zh-Hans.png) | ![The settings in Traditional Chinese](docs/settings-zh-Hant.png) |

<a id="the-map-on-the-driver-display-experiment"></a>
### Map on the driver display

This is experimental: it can stutter, or stop CarPlay.

1. Turn on **Map on the driver display** in the app.
2. In the car, open **Settings > My Car > Displays > Driver Display Information** and choose **Show Map**.
3. Connect the iPhone. Don't start a route in the car's own navigation, as that ends the iPhone's route.

**What the map shows** (version 0.8.3 and later) lets you choose the map, the turns or both, where the next turn sits, the border around it, the time of arrival and the zoom. These are made for Apple Maps. Google Maps may ignore all but the zoom, and Waze has no zoom.

Not every wireless adapter passes the map on. These were tried, on an **IHU 3.2 only**, and need version 0.6.17 or later:

| Wireless adapter | Map on the driver display |
|---|---|
| Carlinkit Mini Ultra 3, firmware 26060818.7115.2 | Works, in a 2019 XC60 |
| Ottocast Mini Cube 3.0 | Works, as another owner told us |
| XUDA 2025 | Doesn't work: leave the map off |

If yours doesn't pass it on, try a cable. If CarPlay hardly loads with your adapter, unplug it and turn the map off.

### Two fingers on CarPlay

Turn this on to pinch to zoom, in apps that support it. Apple Maps needs iOS 26.

## IHU 3.0

* CarPlay is in full view only, with no picture in the tile.
* The driver display map runs at up to 15 pictures a second.
* If the iPhone was connected before you opened the app, it reconnects once. That takes about 10 seconds.

## If something goes wrong

| Problem | What to do |
|---|---|
| CarPlay fills only part of the screen | Unplug the iPhone and connect it again. If it stays small, repeat the [first start](#first-start). |
| The driver display map is gone | Check that it is still on in the app, then reconnect the iPhone. |
| CarPlay ignores touches with two fingers on | Turn **Two fingers on CarPlay** off and reconnect the iPhone. |
| The car's own CarPlay is black | Close CarPlay Full. Only one can show CarPlay at a time. |
| The car says a newer version is installed | Build the file again with higher letters, see below. |

To report a problem, make a folder named `CarPlay-logs` on a USB stick and plug it in. The app copies its last three logs there. Attach them to an [issue](https://github.com/nis057489/Sensus_Fullscreen_Carplay/issues) with your car, IHU version and wireless adapter, if you use one. The app sends nothing anywhere by itself.

The app changes none of the car's files or settings. Restart the head unit without it and the car's own CarPlay is as it was.

## Build it yourself

You need Python 3.9 or newer. Clone with the submodule, as **Download ZIP** leaves it out:

```sh
git clone --recurse-submodules https://github.com/nis057489/Sensus_Fullscreen_Carplay
cd Sensus_Fullscreen_Carplay
pip install ziglang pillow
python carplay-core/build.py --app . usb AA
```

The file is in `build/usb/`. `AA` is its version in letters: the car skips letters it already has, so use higher ones each time (`AB`, `AC`, ...). To use another part number, add it at the end: `usb AA 32218469`.

To run the tests on a PC:

```sh
pip install "unicorn>=2"
python carplay-core/build.py --app .
python carplay-core/build.py --app . --fake30
python tools/translations.py
python tests/test_languages.py
python tests/test_page.py
python tests/unit.py
```

`test_page.py` runs the page in the car's own Qt 5.1.0. It needs Linux with `g++`, `7z` and `Xvfb`, and downloads 166 MB the first time. The packages are named in [tests.yml](.github/workflows/tests.yml).

This repository holds the app's pages and settings. The CarPlay part is [CarPlay Core](https://github.com/nis057489/Sensus-CarPlay-Core), which explains [how it works](https://github.com/nis057489/Sensus-CarPlay-Core/blob/main/docs/how-it-works.md).

## Stargazers

<a href="https://star-history.com/#nis057489/Sensus_Fullscreen_Carplay&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=nis057489/Sensus_Fullscreen_Carplay&type=Date&theme=dark">
    <img alt="Stars of this repository over time" src="https://api.star-history.com/svg?repos=nis057489/Sensus_Fullscreen_Carplay&type=Date">
  </picture>
</a>

## Credits

CarPlay Full began as a cut-down [Lysview](https://github.com/Lystic317/lysviewv2.0) by **Zephyre195**. Most of its code was written with AI. Thanks also to:

* **mazzarin** ([Mjolnir and Stormbreaker](https://github.com/mazzarin/sensus-apps)), for much of the IHU 3.0 support
* **ppftt**, for the map with wireless adapters
* **aaayd** ([SPAppstore](https://github.com/aaayd/SPAppstore)), [OpenIHU](https://github.com/x119/OpenIHU), **Saki** ([sensus-capture](https://github.com/sls13n/sensus-capture)) and **madboydwg** ([vbf-usb-pack](https://github.com/madboydwg/vbf-usb-pack))

## Licence

[GPL 2.0](LICENSE), see [NOTICE.txt](NOTICE.txt). The build tools in `carplay-core/ihu/` are by aaayd under the [PolyForm Noncommercial License](https://github.com/nis057489/Sensus-CarPlay-Core/blob/main/ihu/LICENSE.md), and `carplay-core/ihu/openihu/` is under the [MIT licence](https://github.com/nis057489/Sensus-CarPlay-Core/blob/main/ihu/openihu/LICENSE).

This is an independent project, not affiliated with Volvo or Apple. It contains no Volvo firmware.
