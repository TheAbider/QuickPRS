# Talking to the radio over Bluetooth

QuickPRS cannot read or program a radio by itself yet. The `quickprs radio`
commands are the groundwork: they find the radio, listen to it, and record
what RPM and the radio say to each other, so the programming protocol can be
learned from real sessions instead of guessed.

**None of these commands sends a byte of its own to the radio.** The relay
forwards only what RPM sends, and `replay` sends only the requests RPM sent
in a captured read.

Captures are never overwritten. If the file you name with `--log` already
exists, the command uses the next free name (`read-2.jsonl`, `read-3.jsonl`,
and so on) and tells you which one.

## Bluetooth Classic, not BLE

The XG-100P's Bluetooth is Bluetooth Classic with the Serial Port Profile
(SPP). Windows gives a paired radio an outgoing COM port, and RPM's help
("Setting Up A Bluetooth Connection") describes programming the radio over
that port the same way as over the USB cable: extract (read), write,
activate, and remove mission plans.

## Setup

1. Install pyserial (the standalone EXE already includes it):
   ```bash
   pip install pyserial
   ```
2. Pair the radio. On the radio: SETTINGS > BLUETOOTH, set ENABLED to YES,
   then PAIRING MGNT > ADD NEW and pick the PC; accept the pass key on both.
   Bluetooth must be enabled in the radio's personality
   (Options > Bluetooth Settings).
3. Find its COM port:
   ```bash
   quickprs radio scan          # --ble also lists nearby BLE devices (needs bleak)
   ```

## Listen

```bash
quickprs radio probe --port COM6 --seconds 15 --log first.jsonl
```

Opens the port and prints anything the radio sends. If the radio is off, out
of range, or not paired, you'll get a connection timeout here.

## Record an RPM session

RPM does the talking; QuickPRS only records it. There are two ways.

### From a Bluetooth trace (no driver)

Microsoft's Bluetooth Virtual Sniffer (BTVS, in the free Bluetooth Test
Platform package from Microsoft) records the packets Windows exchanges with
its Bluetooth controller, using Windows' own tracing, and serves them on TCP
for Wireshark. `quickprs radio sniff` reads that stream and keeps only the
serial bytes RPM and the radio exchange. RPM uses the radio's COM port as
usual, and nothing is installed in it or between it and the radio.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="images/sniff-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="images/sniff-phone.svg">
  <source media="(prefers-color-scheme: dark)" srcset="images/sniff-dark.svg">
  <img alt="Harris RPM talks to the XG-100P through the Windows Bluetooth stack, over COM6 and Bluetooth SPP. The stack also sends an HCI trace to btvs.exe -Mode Wireshark, which serves it on TCP port 24352. quickprs radio sniff reads it there and writes read.jsonl." src="images/sniff.svg">
</picture>

1. Install the Bluetooth Test Platform (an MSI from Microsoft; needs admin).
2. In an administrator console, from the package's BTVS folder:
   ```bash
   btvs.exe -Mode Wireshark
   ```
   Click **Full Packet Logging** in its window: without it, large data
   packets are left out of the trace. Wireshark does not need to be
   installed.
3. Turn the radio on and start recording:
   ```bash
   quickprs radio sniff --check --log read.jsonl --note "RPM extract"
   ```
   `--check` first opens the radio's port for a moment (nothing is sent)
   and looks in the trace for its serial channel opening. If it isn't there,
   it tells you why: the sniffer sent nothing, the trace had data packets but
   no channel (Full Packet Logging is off), or the data went to another
   device. It can't tell whether Full Packet Logging is on, because only
   large packets need it. Use `--check COM6` to name the port if more than
   one radio is paired.
4. Once the check has passed, extract the radio in RPM over its Bluetooth
   COM port.
5. Press Ctrl+C in QuickPRS, then close BTVS.

When it stops, `sniff` reports what was in the trace (packets, Bluetooth
data packets, RFCOMM frames and serial channels, links to other devices
it left out) and, if it found no serial data, the likely reason. Then it
says what the session looks like: a read (the radio sent a personality), a
write (RPM sent one), or neither, which can mean that large packets are
missing from the trace.

A full trace contains more than the serial data, including Bluetooth link
keys. QuickPRS saves only the serial bytes and each side's modem lines (the
PC's DTR and RTS, the radio's DSR, CTS, RI, and DCD, from RFCOMM's modem
status commands). It takes them only from the radio's link, once the trace
has shown which link that is. `--pcap trace.pcapng` reads a trace saved from
Wireshark instead. Traces with or without a direction header (pcap link
types 201 and 187) both work.

### Through a virtual null-modem pair

A virtual null-modem pair such as com0com (free, open source) links two COM
ports, for example COM20 and COM21. RPM opens one end, the relay opens the
other and the radio's port, and every byte is passed across and logged:

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="images/relay-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="images/relay-phone.svg">
  <source media="(prefers-color-scheme: dark)" srcset="images/relay-dark.svg">
  <img alt="Harris RPM opens COM20, one end of a virtual null-modem pair made by com0com. quickprs radio relay opens the other end, COM21, and the radio on COM6 over Bluetooth SPP. It passes every byte across and writes read.jsonl." src="images/relay.svg">
</picture>

```bash
quickprs radio relay --pc-port COM21 --radio-port COM6 --log read.jsonl --note "RPM extract"
```

Then point RPM's connection at COM20 and extract the radio's personality as
usual. The relay also copies RPM's DTR/RTS lines to the radio's port.

com0com's signed x64 driver can't load while Windows 11's Memory Integrity
(Core isolation) is on, because its INIT section is writable and executable.
Use the Bluetooth trace instead of turning Memory Integrity off.

## Look at a capture

```bash
quickprs radio analyze read.jsonl
quickprs radio analyze read.jsonl --transcript 60
quickprs radio analyze read.jsonl --extract radio.PRS
quickprs radio analyze read.jsonl --against rpm-saved.PRS
```

`analyze` counts the bytes and messages in each direction and lists the most
common message sizes and first bytes, readable strings, and any MFC class
names it finds. A message is a run of chunks going the same way with less
than 50 ms between them. A serial read returns whatever has arrived, so one
message often comes in several chunks.

- `--transcript N` lists the first N messages (40 without a number) with
  their time, direction, length, and first bytes. That's where a protocol's
  framing usually shows first.
- `--against FILE` compares the capture with a .PRS that RPM saved from the
  same radio. It looks for the file in the radio's answers (and, for a write,
  in RPM's requests) and shows how much of it is there, in how many pieces,
  how big they are, and which bytes sit between them. If the radio sends the
  personality the way RPM saves it, split into packets, each piece is one
  packet's data, and the bytes between two pieces are the end of one packet
  and the start of the next. That's the framing to decode first. It also
  lists the parts of the file it didn't find: a byte RPM changes when it
  saves, or a packet missing from the trace.
- `--extract FILE` saves a personality found in the radio's replies. Protocol
  bytes after the personality can end up in that file, so compare it with the
  .PRS that RPM saved in the same session. Don't treat it as a finished file.

A capture is a JSON Lines file: a header line, then one line per chunk read
(`t` seconds since the start, `dir` `pc>radio` or `radio>pc`, `hex` bytes)
and modem-line events.

## Replay a read

```bash
quickprs radio replay read.jsonl --requests 3
quickprs radio replay read.jsonl
```

`replay` takes the requests from a captured read, sends them to the radio
again in the same order, and compares each answer with the one RPM got. It's
the first test of whether QuickPRS can read the radio on its own. If every
answer matches, RPM's requests can become QuickPRS's own read command.

It stops at the first answer that's different and says where (`--keep-going`
sends the rest anyway). A different answer means something in the session
changes every time, like a counter, a timestamp, or a challenge, and those
bytes need decoding first. It also stops if the radio doesn't answer.
`--requests N` sends only the first N requests.

Only reads can be replayed. The capture has to show the radio sending a
personality and RPM sending none, and RPM must have sent less than the
radio. A write, an activate, or a remove changes the radio, so a capture of
one of those is refused before the port is even opened.

If RPM got no answer to a request, `replay` waits as long as RPM did before
it sends the next one (up to 5 seconds). It also sets DTR and RTS the way RPM
had them for its first request, if the capture recorded them. The replay is
saved as a capture too (`replay.jsonl` by default), so `analyze` and
`--extract` work on it.

## Next steps

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="images/next-steps-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="images/next-steps-phone.svg">
  <source media="(prefers-color-scheme: dark)" srcset="images/next-steps-dark.svg">
  <img alt="Capture RPM extracting, then replay the read. If the answers are the same, read a radio with QuickPRS. If they differ, decode the framing and commands first. After that capture RPM writing, and last write a radio with QuickPRS." src="images/next-steps.svg">
</picture>

Writing comes last, and only once reading works and the write session is
understood byte for byte. A bad write can leave a radio unusable.
