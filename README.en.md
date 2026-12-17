# RTVCPlay for Kodi

[Español](README.md)

An unofficial Kodi addon that plays RTVCPlay's free catalog on a television: films, series, short films and RTVC's live channels (Señal Colombia, Canal Institucional and Radiónica). The addon queries the same public API that rtvcplay.co uses and plays content through InputStream Adaptive, which adjusts quality to the available bandwidth.

RTVCPlay only offers mobile apps. This addon makes the catalog navigable with a remote control from a TV box running Kodi.

## Screenshots

| Main menu | Catalog | Playback |
|---|---|---|
| ![Main menu with the live section and the 9 categories](docs/screenshots/01-root.png) | ![Fiction film list with poster and synopsis](docs/screenshots/02-films.png) | ![Playback at 1080 HD with H.264](docs/screenshots/03-playback.png) |

## Content, trademark and scope

- **Content.** The films, series and live feeds belong to RTVC Sistema de Medios Públicos and to the third parties that license their works to it. The addon hosts and copies no content: it plays the streams directly from RTVC's servers.
- **Trademark.** RTVCPlay is a registered trademark of RTVC. This project is not affiliated with or endorsed by RTVC. The name is used only to identify the service being played.
- **Coverage.** Most of the catalog is restricted to Colombia. The addon makes no attempt to bypass that restriction.

## Requirements

- Kodi 21 (Omega) or later. Tested on Kodi 21.3 on an Android 11 TV box.
- An internet connection in Colombia.
- InputStream Adaptive. Kodi installs it automatically from its official repository when the addon is installed.

## Installation

The file `plugin.video.rtvcplay-<version>.zip` is available in the repository's **Releases** section. Install the zip as it is, without unpacking it.

### Option 1: USB drive

1. Copy the zip to a USB drive.
2. Connect the drive to the TV box.
3. In Kodi, go to **Settings → System → Add-ons**, enable **Unknown sources** and accept the warning.
4. Return to **Add-ons**, select the open-box icon (top left corner) and choose **Install from zip file**.
5. Select the USB drive and the zip file.
6. Wait for the add-on installed notification.

### Option 2: download on the TV box

1. Download the zip from **Releases** with the TV box's browser. The file is saved to the **Download** folder.
2. Follow steps 3 to 6 of option 1, selecting the **Download** folder in step 5.
3. If Kodi does not show the folder, grant the storage permission in Android: **Settings → Apps → Kodi → Permissions → Files and media → Allow**.

## Usage

The addon is located under **Add-ons → Video add-ons → RTVCPlay**.

- The first entry is **En vivo** (live). The 9 catalog categories follow.
- Films play when selected. Series open their episode list.
- **Radio Nacional** and **Informativo** currently fail on RTVC's side: the first answers "access denied" and the second has no signal. The addon shows the error and keeps working.

## Updating

Install the zip of the new version with the same procedure. Kodi treats a higher version number as an update, so the previous version does not need to be uninstalled.

## Troubleshooting

- **The menu does not load.** Check the internet connection and make sure no VPN routes traffic outside Colombia.
- **The menu loads but video does not start.** Check that InputStream Adaptive is enabled under **Add-ons → My add-ons → VideoPlayer InputStream**.
- **An error notification appears.** The details are recorded in Kodi's log with the prefix `[RTVCPlay]`.

## Code structure

- `plugin.video.rtvcplay/resources/lib/rtvc.py`: client for the public API, in standard Python with no Kodi dependency.
- `plugin.video.rtvcplay/main.py`: the Kodi router. It builds the menus and hands the stream URL to InputStream Adaptive.

To build the zip:

```
zip -r plugin.video.rtvcplay-<version>.zip plugin.video.rtvcplay -x '*.pyc' -x '*__pycache__*'
```

## License

The code is distributed under the MIT license (see [LICENSE](LICENSE)). The license covers the code only and grants no rights over RTVC's content, streams, names or logos.
