# DDM German Music Pack

DayZ addon for [Zen's Music](https://steamcommunity.com/sharedfiles/filedetails/?id=3412251200). The 1.0.1 configuration defines 49 cassettes with 554 track listings. Each cassette has a short inventory name, a track list, a running time and separate artwork for sides A and B.

**Source only.** This repository contains no recordings, packed mods, signatures or signing keys. Cloning it does not install a playable music pack. Supply audio you have permission to use. The track list is metadata and grants no rights to any recording.

[Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3861569804) · 1.0.1 removes one cassette and six recordings. Replace the server entries from the previous release. The other 49 class names and the signing key are unchanged. For a new Workshop item, use a unique folder, prefix and PBO name. Never reuse this project’s Workshop ID.

## Contents

| Path | Purpose |
| --- | --- |
| [addons/DDM_GMP_Pack](addons/DDM_GMP_Pack) | Release configuration, PBO prefix, 49 P3D models and 49 PAA textures |
| [ServerFiles/Tracklist.txt](ServerFiles/Tracklist.txt) | Tracks, cassette classes and start times |
| [ServerFiles](ServerFiles) | Class names, Central Economy types and optional Dr_J0nes Trader entries |
| [tools](tools) | PowerShell build entry point, Python generators and reusable cassette mesh |
| [mod.cpp](mod.cpp) | DayZ launcher metadata |

## Build with your own recordings

Use Windows with PowerShell 7, Python 3.10 or newer, Pillow, Arial Bold, FFmpeg with libvorbis, FFprobe and DayZ Tools. From the repository root, adjust the example paths to your installation.

```powershell
python -m pip install Pillow
./tools/Build-MusicPack.ps1 -Source 'D:\MyMusic' -FFmpegDir 'D:\FFmpeg\bin' -Tools 'D:\SteamLibrary\steamapps\common\DayZ Tools\Bin'
```

Use a separate source folder with artist and album subfolders and numbered tracks. Supply artist, album, title, track and disc tags where available. The generator includes handling for the original collection's folder layout in [music.py](tools/music.py).

The build regenerates the configuration, artwork and server files from your inputs. It encodes one continuous Vorbis stream per tape at 44.1 kHz stereo. The default 60-minute target splits albums between tracks. Change it with `-Minutes`. The two labels are visual variants of the same tape.

The installable folder appears under `dist/@DDM_GermanMusicPack`. Use the server files generated alongside your build if the songs or album names differ. To make an independent pack, supply unique values for `-Prefix`, `-Pbo`, `-Folder` and `-Title`.

The first build creates a local key pair. Keep `work/sign` private and back it up separately for updates. The public key is copied into the built mod's Keys folder. The script checks the signature using DSCheckSignatures. Generated reports can contain source paths. The Git allowlist excludes local output, source audio, caches, reports and keys.

The prebuilt `DDM_Cassette.template` is sufficient for normal builds. Only editing the mesh with [shell.py](tools/shell.py) requires py3d-dayz 1.10.1.

## Existing configuration

To assemble the checked-in configuration manually, use the PBO prefix `DDM_GMP_Pack`. Each sample reference in [config.cpp](addons/DDM_GMP_Pack/config.cpp) expects a matching local file under `addons/DDM_GMP_Pack/audio/<cassette_class>.ogg`. Check the duration against `playSeconds` before packing and signing. The automatic builder above generates a fresh set from audio instead of consuming this snapshot.

## Server setup

Install [CF](https://steamcommunity.com/sharedfiles/filedetails/?id=1559212036), [Zens Core Mod](https://steamcommunity.com/sharedfiles/filedetails/?id=3702420204) and Zen's Music on the client and server. [Charts Music](https://github.com/Deagles12/dayz-charts-music) is optional.

```text
"-mod=@CF;@Zens Core Mod;@Zens Music;@DDM_GermanMusicPack"
```

Copy the matching public .bikey into the server keys folder. Keep the .bisign next to its PBO. Register the generated types.xml once in the mission economy. If using Dr_J0nes Trader, insert the generated TraderConfig.txt block inside a trader section.
