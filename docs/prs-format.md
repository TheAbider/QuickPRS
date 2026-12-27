# The .PRS file format

A .PRS personality is the saved state of RPM's document, written with
Microsoft MFC's `CArchive` serialization (RPM's `persdata.dll` links
`mfc100.dll`). QuickPRS reads a file into a tree that keeps every byte
(`quickprs/archive.py`), edits the tree, and writes it back with the
archive's bookkeeping recomputed, so edits keep the structure RPM reads.

## Two rules every edit has to keep

**Class and object numbering.** The archive numbers every class and every
object as it writes them, starting at 1 (0 is the null object). The first
object of a class is written as `FF FF`, the class schema (2 bytes), the
name length (2 bytes) and the name. Every later object of that class is the
2-byte tag `0x8000 | class index`.

**List counts.** A list is a 2-byte count followed by its objects.

So adding one talkgroup changes the count in front of its list, the index of
every class that first appears after it, and with that every later tag. RPM's
loader (`CArchive::ReadObject`) rejects a tag that doesn't point to the class
it expects (`badIndex`, `badClass`) and a class written with a different
schema (`badSchema`).

```mermaid
---
config:
  look: classic
  theme: base
  htmlLabels: false
  flowchart: {wrappingWidth: 900, padding: 16, diagramPadding: 10, nodeSpacing: 30, rankSpacing: 42}
  themeVariables: {primaryColor: "#1b2733", primaryTextColor: "#e6edf3", primaryBorderColor: "#3fb68b", lineColor: "#7d8794", clusterBkg: "#8b949e1f", clusterBorder: "#8b949e80", titleColor: "#737d88", edgeLabelBackground: "#303a46"}
  themeCSS: ".node rect, .cluster rect {rx: 8px; ry: 8px} .edgeLabel rect, .edgeLabel .background {opacity: 1; fill: #303a46; rx: 5px} .edgeLabel text, .edgeLabel tspan {fill: #e6edf3; font-size: 14px} .cluster-label text, .cluster-label tspan {font-weight: 600}"
---
flowchart TB
    A["FF FF, schema, name<br/>first CP25Group<br/>(class gets index n)"] --> B["object data"]
    B --> C["0x8000 #124; n<br/>next CP25Group"]
    C --> D["object data"]
    D --> E["..."]
    X["a class or object<br/>inserted earlier"] -.->|"shifts n and<br/>every later tag"| C
```

QuickPRS 1.0.x copied these tags from the source file, which only works as
long as nothing before them changes. Since 1.1 it rebuilds them on every save.

## Document order

RPM writes the parts of a personality in this order:

```mermaid
---
config:
  look: classic
  theme: base
  htmlLabels: false
  flowchart: {wrappingWidth: 900, padding: 16, diagramPadding: 10, nodeSpacing: 30, rankSpacing: 20}
  themeVariables: {primaryColor: "#1b2733", primaryTextColor: "#e6edf3", primaryBorderColor: "#3fb68b", lineColor: "#7d8794", clusterBkg: "#8b949e1f", clusterBorder: "#8b949e80", titleColor: "#737d88", edgeLabelBackground: "#303a46"}
  themeCSS: ".node rect, .cluster rect {rx: 8px; ry: 8px} .edgeLabel rect, .edgeLabel .background {opacity: 1; fill: #303a46; rx: 5px} .edgeLabel text, .edgeLabel tspan {fill: #e6edf3; font-size: 14px} .cluster-label text, .cluster-label tspan {font-weight: 600}"
---
flowchart TB
  P["CPersonality header<br/>fields, radio type list"]
  S["systems list<br/>CConvSystem · CP25TrkSystem · CP25ConvSystem<br/>(P25 trunked systems hold their ECC list)"]
  T["trunk sets<br/>CTrunkSet → CTrunkChannel"]
  B6["6 bytes"]
  C["conventional sets<br/>CConvSet → CConvChannel"]
  O["options list<br/>CGenRadioOpts, CP25tWanOpts, CPrgrmICall,<br/>CPrgrmPhoneCall, CType99Opts, …"]
  F["personality name, user,<br/>band limits, radio type"]
  G["group sets<br/>CP25GroupSet → CP25Group"]
  PC["P25 conventional sets<br/>CP25ConvSet → CP25ConvChannel"]
  U["a list that is empty in every file seen so far"]
  I["IDEN sets<br/>CIdenDataSet → CDefaultIdenElem"]
  X["tail: radio options XML, terminator"]
  P --> S --> T --> B6 --> C --> O --> F --> G --> PC --> U --> I --> X
```

Trunk channels are stored as RPM shows them: transmit is the site's uplink
(806 MHz on an 800 MHz system) and receive the downlink (851 MHz).

## What happens on save

```mermaid
---
config:
  look: classic
  theme: base
  htmlLabels: false
  flowchart: {wrappingWidth: 900, padding: 16, diagramPadding: 10, nodeSpacing: 30, rankSpacing: 42}
  themeVariables: {primaryColor: "#1b2733", primaryTextColor: "#e6edf3", primaryBorderColor: "#3fb68b", lineColor: "#7d8794", clusterBkg: "#8b949e1f", clusterBorder: "#8b949e80", titleColor: "#737d88", edgeLabelBackground: "#303a46"}
  themeCSS: ".node rect, .cluster rect {rx: 8px; ry: 8px} .edgeLabel rect, .edgeLabel .background {opacity: 1; fill: #303a46; rx: 5px} .edgeLabel text, .edgeLabel tspan {fill: #e6edf3; font-size: 14px} .cluster-label text, .cluster-label tspan {font-weight: 600}"
---
flowchart TB
    E["edit"] --> W["walk the archive"]
    W -->|"follows"| R["recompute tags and counts"]
    R --> OK["write"]
    W -->|"no longer follows,<br/>but did when loaded"| NO["refuse to write<br/>(UnsafeWriteError)"]
    W -->|"never followed<br/>(unknown RPM layout)"| PASS["write unchanged,<br/>with a warning"]
```

`quickprs repair` rewrites the stale tags and counts in a file saved by
QuickPRS 1.0.x.

## Not yet confirmed

These fields are read and written as they are, but their meaning has not
been checked against RPM:

- **IDEN elements:** QuickPRS reads the first two fields (4 bytes, then 2)
  as channel spacing and bandwidth. One RPM-saved table has an element with
  base 851.00625 MHz holding 12500 in the first and 6250 in the second; that
  base reaches the system's channels (851.0125 MHz and up) only in 6.25 kHz
  steps, so the two may be swapped. One RPM save with a single IDEN value
  changed would settle it.
- **Enhanced control channel (ECC) entries:** four numbers per entry; how
  they map to RFSS, site and channel has not been confirmed.
- **IDEN sets of systems on two bands:** RPM's IDEN sets for 700/800 MHz
  networks hold both bands, in the same four slots in both RPM-saved
  examples: 0 = 800 MHz FDMA, 1 = 700 MHz FDMA, 2 = 800 MHz TDMA,
  3 = 700 MHz TDMA. QuickPRS's standard IDEN templates cover one band,
  chosen from a system's first frequency, so for a system with sites in both
  bands, the other band is missing. It isn't known whether the radio takes
  channel identifiers from its programmed IDEN set or learns them from the
  system's broadcasts. That decides whether the slot numbers have to match
  the system's.
- **Analog channel fields RPM always sets:** every analog channel RPM
  creates, with or without tones, holds 85 in both 2-byte fields after the
  tone strings (QuickPRS calls them `tx_addr` and `rx_addr`) and 1 in flag
  byte 22 (`tone_mode`). QuickPRS 1.2 and later write the same in new
  channels. Earlier versions wrote 0, 0, and 0, and it isn't known what
  difference that makes on the radio.

### How to settle them in RPM

Each check works the same way: save a file, change one thing, save a copy,
and let `quickprs compare` show which field changed. Work on a copy of a
personality, never on the one in a radio.

```bash
quickprs compare before.PRS after.PRS
```

1. **IDEN spacing and bandwidth.** Open a personality with an IDEN set
   and save it as `iden-a.PRS`. Change only the channel spacing of one
   element (12.5 to 6.25 kHz, say), save as `iden-b.PRS`. Put it back,
   change only that element's bandwidth, save as `iden-c.PRS`. Comparing
   a with b, then a with c, shows which field each setting is.
2. **ECC entries.** Save a personality whose P25 system has enhanced
   control channel entries as `ecc-a.PRS`. Change one number in one entry
   (its RFSS, its site, or its channel, one at a time), saving after each
   as `ecc-b.PRS`, `ecc-c.PRS` and so on.
3. **IDEN sets of systems on two bands.** In RPM, open (or add) a P25
   system with both 700 and 800 MHz sites and look at the IDEN set it
   uses: which slots hold which band, and whether RPM fills them from the
   system's data or a default. Save it as `iden-mixed.PRS`.
4. **The analog channel fields.** Add a conventional channel in RPM with
   no tones and save as `ch-a.PRS`. Give it a CTCSS tone, save as
   `ch-b.PRS`; switch the tone to DCS, save as `ch-c.PRS`. If RPM shows a
   squelch or signaling type for the channel, change it on its own too.
   A field that stays at 85 through all of these is a constant. One that
   changes shows what it depends on.

Send in the saved files or the `compare` output, and the field names in
QuickPRS will be fixed to match.
