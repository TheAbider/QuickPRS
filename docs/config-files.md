# Config Files

INI-style config files let you define an entire radio personality in one place:

```ini
[personality]
name = PATROL.PRS
author = Dispatch

; Example values: use your system's real IDs and frequencies.
[system.COUNTY]
type = p25_trunked
long_name = COUNTY P25
system_id = 100
wacn = 781824

[system.COUNTY.frequencies]
; tx_freq (radio transmit = site uplink), rx_freq (site downlink)
1 = 806.0125,851.0125
2 = 806.5125,851.5125
3 = 807.0125,852.0125

[system.COUNTY.talkgroups]
; id, short_name, long_name
1 = 1000,PD DISP,Police Dispatch
2 = 1001,PD TAC1,Police Tactical 1
3 = 2000,FD DISP,Fire Dispatch

[channels.MURS]
template = murs

[channels.NOAA]
template = noaa

[channels.INTEROP]
template = interop

[channels.LOCAL]
; short_name, tx_freq, rx_freq, tx_tone, rx_tone, long_name[, flags]
; flags: any of nb (narrowband), rxonly, noscan
1 = RPT 147,147.600,147.000,100.0,100.0,147.00+ Repeater
2 = SIMPLEX,146.520,146.520,,,2m Calling
3 = MURS 1,151.820,151.820,,,MURS 1,nb
4 = NOAA WX,162.550,162.550,,,NOAA Seattle,rxonly noscan

[options]
gps.gpsMode = ON
bluetooth.btMode = OFF
misc.password = 1234
```

Build with: `quickprs build patrol.ini -o patrol.PRS`

A config file is a recipe, not a copy. `export-config` writes only what `build`
can make: systems with their IDs, frequencies, and talkgroups, channels with
their tones and flags, and radio options. `build` creates the IDEN tables from
the frequencies and gives each system its own sets. Everything else gets its
default. For a complete copy that imports back byte for byte, use `export-json`
and `import-json`.

## Built-in Templates

| Template | Channels | Description |
|----------|----------|-------------|
| `murs` | 5 | Multi-Use Radio Service (151-154 MHz) |
| `gmrs` | 22 | General Mobile Radio Service (462-467 MHz) |
| `frs` | 22 | Family Radio Service (462-467 MHz) |
| `marine` | 15 | Marine VHF (156-157 MHz) |
| `noaa` / `weather` | 7 | NOAA Weather Radio (162 MHz) |
| `interop` | 23 | National interoperability (NIFOG): VHF, UHF and 800 MHz calling and tactical channels |
| `public_safety` | 10 | Public Safety simplex frequencies |

Usage: `quickprs inject file.PRS conv --template murs`
