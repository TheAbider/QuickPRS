# QuickPRS

Creates and edits personality files (.PRS) for the Harris XG-100P radio. It can build one from RadioReference, from other programs' files, or from a config file.

> [!CAUTION]
> **This is a proof of concept, and it isn't finished.** A wrong personality file **may brick your radio**. The file format was reverse engineered and tested against files saved by RPM, not on every hardware revision and firmware version of the XG-100P. Keep backups of personalities that work, run `quickprs validate`, and try new files on a radio you can afford to lose. You use it at your own risk. Not affiliated with or endorsed by L3Harris Technologies.

It only writes the file. To get it onto the radio you still need Harris RPM. **File > Open in RPM** saves the file and opens it there.

<picture>
  <source media="(max-width: 600px)" srcset="docs/images/window-phone.png">
  <img alt="The QuickPRS window with its demo radio open: on the left the radio as a tree of systems, sets, and channels, on the right its statistics" src="docs/images/window.png">
</picture>

## What it can do

- Pull a P25 trunked system from RadioReference (talkgroups, sites, frequencies, control channels) and build the personality from it
- Import CHIRP, Uniden Sentinel, SDRTrunk, CSV, and JSON, and export to those plus DSD+ and Markdown
- Build a whole radio from one [config file](docs/config-files.md)
- Add channel templates: MURS, GMRS, FRS, marine, NOAA weather, interop, public safety
- Check a file against the XG-100P's limits, and repair damaged files
- Make the same setup for many radios with their own unit IDs, and find the one that's different

There's a GUI and [about 60 commands](docs/commands.md). `quickprs radio` is the start of reading radios over Bluetooth, but it can't do that yet ([notes](docs/bluetooth.md)).

## Install

Get the EXEs from [Releases](../../releases). `QuickPRS.exe` is the GUI and `QuickPRS-cli.exe` runs the commands. Or run it from source with Python 3.10 or newer:

```bash
pip install -r requirements.txt
python -m quickprs          # GUI
python -m quickprs --help   # commands
```

Some extras need their own packages:

- `sv-ttk` and `darkdetect`: the theme and dark mode
- `windnd`: drag and drop (Windows)
- `zeep`: the RadioReference API
- `pyserial` and `bleak`: Bluetooth

## Examples

Step by step:

```bash
quickprs create radio.PRS --name "PATROL"
quickprs inject radio.PRS p25 --name PSERN --sysid 939 --wacn 781824 --freqs-csv freqs.csv --tgs-csv tgs.csv
quickprs inject radio.PRS conv --template noaa
quickprs validate radio.PRS
```

From a config file:

```bash
quickprs build patrol.ini -o radio.PRS
quickprs validate radio.PRS
```

From RadioReference, with a premium account and an API key:

```bash
quickprs create radio.PRS --name "PATROL"
quickprs auto-setup radio.PRS --sid 8155 --username YOUR_USER --apikey YOUR_KEY
quickprs validate radio.PRS
```

It asks for your password. You can also set `QUICKPRS_RR_USER`, `QUICKPRS_RR_PASSWORD`, and `QUICKPRS_RR_APIKEY`.

From RadioReference without a key, copy the talkgroup and frequency tables from the website into text files:

```bash
quickprs import-paste radio.PRS --name PSERN --sysid 939 --wacn 781824 --tgs-file tgs.txt --freqs-file freqs.txt
```

The GUI has a wizard for the RadioReference import.

The built-in list of US P25 systems is only a starting point. Its system IDs and WACNs are unverified unless marked, and a wrong one keeps a radio off the system.

## Tests

`python -m pytest tests/ -q`. The ones that need real `.PRS` files skip themselves, because those files aren't in this repo.

The file format is described in [docs/prs-format.md](docs/prs-format.md).

## Disclaimer

- This software comes as is, with no warranty of any kind. The authors aren't responsible for damage to radios, equipment, or property.
- QuickPRS is an independent project. It is not affiliated with, endorsed by, or supported by L3Harris Technologies, Harris Corporation, or any radio manufacturer. XG-100P, RPM, and related trademarks belong to their owners.
- You are responsible for following the FCC's rules and your local laws.

MIT license.
