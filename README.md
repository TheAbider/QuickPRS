<p align="center">
  <img src=".github/assets/banner.png" alt="QuickPRS" width="100%">
</p>
<p align="center">
  <strong>A whole radio, set up in a few commands.</strong>
</p>
<p align="center">
  Creates and edits Harris XG-100P personality files (.PRS) from RadioReference, spreadsheets, or a small config file.
</p>
<p align="center">
  <a href="#features">Features</a> &bull;
  <a href="#quick-start">Quick Start</a> &bull;
  <a href="#radioreference">RadioReference</a> &bull;
  <a href="docs/commands.md">Commands</a> &bull;
  <a href="docs/config-files.md">Config Files</a> &bull;
  <a href="docs/prs-format.md">File Format</a> &bull;
  <a href="CHANGELOG.md">Changelog</a>
</p>
<p align="center">
  <img alt="Status: proof of concept" src="https://img.shields.io/badge/status-proof%20of%20concept-orange">
  <a href="https://github.com/TheAbider/QuickPRS/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/TheAbider/QuickPRS/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-green">
</p>

---

> [!CAUTION]
> **This is a proof of concept, and it isn't finished.** A wrong personality file **may brick your radio**. The file format was worked out by reverse engineering and tested against files saved by RPM, not on every hardware revision and firmware version of the XG-100P. Keep backups of personalities that work, run `quickprs validate`, and try new files on a radio you can afford to lose. You use it at your own risk. Not affiliated with or endorsed by L3Harris Technologies.

QuickPRS writes the personality file. It doesn't load it onto the radio: for that you still need Harris RPM. **File > Open in RPM** saves the file and opens it there, ready to write.

![The QuickPRS window with its demo radio open](docs/images/window.png)

## Features

**From RadioReference to a radio file.** Pulls a P25 trunked system with its talkgroups, sites, frequencies, and control channels, and builds the personality from it. With a premium account through the API, or by pasting the tables from the website. [More below.](#radioreference)

**From whatever you already have.** Imports CHIRP, Uniden Sentinel, and SDRTrunk files, CSV, and JSON. Or describe the whole radio in one [config file](docs/config-files.md). Exports to all of those, plus DSD+ and Markdown.

**A window or a command line.** The app has a tree view, inline editing, drag and drop, and an import wizard. More than 60 [commands](docs/commands.md) do the same from scripts.

**Templates.** MURS, GMRS, FRS, marine, NOAA weather, interop, and public safety channels are built in, and so are profiles for fire, law enforcement, EMS, and search and rescue. The list of 28 US P25 systems is only a starting point: confirm the IDs before you program them.

**Checks before you save.** Validates against the XG-100P's limits, estimates the capacity, and refuses to save an edit that breaks the file's structure. `repair` fixes damaged files.

**Every byte accounted for.** A personality that's read and written back comes out byte for byte the same. The [format notes](docs/prs-format.md) explain how the files are built.

**Fleets.** Builds the same setup for many radios with their own unit IDs, and finds the one that's different.

**Bluetooth groundwork.** `quickprs radio` finds a paired radio, records what RPM says to it, and compares that with the saved file. The goal is to read radios directly one day. [docs/bluetooth.md](docs/bluetooth.md) has the details.

## Quick Start

Download the EXEs from [Releases](../../releases), no Python needed: `QuickPRS.exe` is the app, and `QuickPRS-cli.exe` runs the commands from a console. Or run it from source:

```bash
pip install -r requirements.txt
python -m quickprs          # the app
python -m quickprs --help   # the commands
```

Build a radio step by step:

```bash
quickprs create radio.PRS --name "PATROL"
quickprs inject radio.PRS p25 --name PSERN --sysid 939 --wacn 781824 --freqs-csv freqs.csv --tgs-csv tgs.csv
quickprs inject radio.PRS conv --template noaa
quickprs inject radio.PRS conv --template interop
quickprs validate radio.PRS
```

Or from a config file:

```bash
quickprs build patrol.ini -o radio.PRS
quickprs set-option radio.PRS gps.gpsMode ON
quickprs validate radio.PRS
```

<details>
<summary>Optional packages</summary>

- `sv-ttk`: the modern theme
- `darkdetect`: follows Windows' dark mode
- `windnd`: drag and drop of files (Windows)
- `zeep`: the RadioReference API (needs a premium subscription)
- `pyserial`: serial and Bluetooth ports for `quickprs radio`
- `bleak`: a scan for Bluetooth LE devices (`quickprs radio scan --ble`)

</details>

## RadioReference

With a premium account and an API key, one command does everything:

```bash
quickprs create radio.PRS --name "PATROL"
quickprs auto-setup radio.PRS --sid 8155 --username YOUR_USER --apikey YOUR_KEY
quickprs validate radio.PRS
```

`auto-setup` fetches the system, creates the frequency and talkgroup sets with sensible short names, detects the IDEN parameters, adds the enhanced control channels, fills in WACN, system ID, and WAN settings, and checks the result against the radio's limits. It asks for your password when you run it. `QUICKPRS_RR_USER`, `QUICKPRS_RR_PASSWORD`, and `QUICKPRS_RR_APIKEY` work too.

No API key? Copy the talkgroup and frequency tables from the website into text files:

```bash
quickprs import-paste radio.PRS --name PSERN --sysid 939 --wacn 781824 --tgs-file tgs.txt --freqs-file freqs.txt
```

The app does the same with a wizard: pick a system, filter talkgroups by category and service, and see everything before it goes in.

| Data | Source | Details |
|------|--------|---------|
| Talkgroups | Categories and service tags | ID, short name, description, mode, encryption status |
| Frequencies | All sites | TX/RX pairs with LCN mapping |
| IDEN parameters | Channel identifiers | Base frequency, spacing, bandwidth, FDMA/TDMA |
| Control channels | Site details | Enhanced CC entries with NAC and RFSS |
| System config | System metadata | WACN, system ID, system type, WAN configuration |

## Tests

```bash
python -m pytest tests/ -q
```

More than 5,600 tests. The ones that need real `.PRS` files skip themselves, because those files aren't in this repository.

## Disclaimer

- This software comes as is, with no warranty of any kind. The authors aren't responsible for damage to radios, equipment, or property.
- A wrong personality file can damage or disable a radio. Test on equipment that isn't critical, and always keep backups of personalities that work.
- QuickPRS is an independent project. It is not affiliated with, endorsed by, or supported by L3Harris Technologies, Harris Corporation, or any radio manufacturer. XG-100P, RPM, and related trademarks belong to their owners.
- You are responsible for following the FCC's rules and your local laws.
- The built-in list of P25 systems is only a starting point. Its system IDs and WACNs are unverified unless marked, and a wrong one keeps a radio off the system.

## License

MIT. See [LICENSE](LICENSE).
