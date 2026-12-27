# Commands

Every command has its own help: `quickprs <command> --help`. New here? `quickprs tutorial` walks you through the basics, and `quickprs demo` builds an example radio.

| Command | Description |
|---------|-------------|
| `create` | Create a new blank PRS file |
| `build` | Build a complete PRS from an INI config file |
| `wizard` | Interactive guided personality setup |
| `fleet` | Batch-build for a fleet of radios with unique unit IDs |
| `inject p25` | Add a P25 trunked system with frequencies and talkgroups |
| `inject conv` | Add conventional channels (from CSV or built-in template) |
| `inject talkgroups` | Add talkgroups to an existing group set |
| `clone` | Clone a specific system from one PRS file to another |
| `clone-personality` | Create a modified copy of a personality |
| `merge` | Merge systems and channels from one PRS into another |
| `remove` | Remove a system, trunk set, group set, or conv set |
| `edit` | Edit personality metadata or rename sets |
| `rename` | Batch rename channels/talkgroups with regex patterns |
| `sort` | Sort channels or talkgroups by name, frequency, or ID |
| `set-option` | Get/set radio options (GPS, audio, bluetooth, display, etc.) |
| `encrypt` | Set/clear P25 encryption on talkgroups |
| `set-nac` | Set Network Access Code on P25 conv channels |
| `bulk-edit` | Batch-modify talkgroup or channel settings |
| `renumber` | Auto-number channels sequentially |
| `auto-name` | Auto-generate talkgroup short names from long names |
| `auto-setup` | One-click P25 system setup from RadioReference |
| `import-rr` | Import a P25 system from RadioReference API |
| `import-paste` | Import from pasted RadioReference text |
| `import-scanner` | Import from CHIRP, Uniden, or SDRTrunk CSV |
| `import-json` | Create a PRS from a JSON file |
| `import-csv` | Import talkgroup, trunk, conventional and P25 conventional sets from CSV (the `export-csv` format) |
| `convert` | Convert between PRS, JSON, INI, CSV, CHIRP and Markdown |
| `preset` | Apply named option presets (GPS, covert, quiet, etc.) |
| `favorites` | Bookmark systems, talkgroups, channels and templates |
| `systems` | Browse/search/add from built-in P25 system database |
| `template-csv` | Generate blank CSV/INI templates for data entry |
| `validate` | Validate PRS file against XG-100P hardware limits |
| `capacity` | Show memory usage and remaining capacity |
| `repair` | Fix corrupted PRS files or salvage data |
| `info` | Print personality summary (`--detail` for full breakdown) |
| `stats` | Show channel statistics and frequency band analysis |
| `compare` | Compare two PRS files (`--detail` for semantic diff) |
| `diff-report` | Generate personality change report between two files |
| `export` | Export to CHIRP, Uniden, SDRTrunk, DSD+, or Markdown format |
| `export-csv` | Export all data to CSV files |
| `export-json` | Export PRS to structured JSON |
| `report` | Generate full HTML report of radio configuration |
| `card` | Generate printable summary reference card |
| `zones` | Generate and export zone plans |
| `freq-tools` | Frequency reference (repeater offsets, CTCSS tones, channel lookup) |
| `list` | Quick-list systems, talkgroups, channels, frequencies, or options |
| `dump` | Dump raw section structure and hex data |
| `diff-options` | Compare radio options between two PRS files |
| `iden-templates` | List standard IDEN frequency templates |
| `cleanup` | Find and fix duplicates and unused sets |
| `search` | Search across PRS files for frequencies, talkgroups, or names |
| `backup` | Create, list, or restore timestamped backups |
| `health` | Configuration health check with best practice suggestions |
| `suggest` | Smart improvement suggestions with ready-to-run commands |
| `freq-map` | Frequency spectrum map visualization |
| `fleet-check` | Compare configs across multiple radios for consistency |
| `snapshot` | Save/compare configuration snapshots for change tracking |
| `profiles` | Department-specific profiles (fire, law, EMS, SAR) |
| `export-config` | Export PRS to editable INI config file |
| `watch` | File watcher with auto-validation on change |
| `cheat-sheet` | Quick reference of common CLI workflows |
| `radio` | Find a paired radio, listen to it, or log RPM talking to it ([docs](bluetooth.md)) |
| `tutorial` | Interactive step-by-step CLI tutorial |
| `demo` | Build an example patrol radio from scratch, non-interactively |
| `about` | Project info and statistics |
