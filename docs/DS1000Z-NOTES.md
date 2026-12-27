# Notes on the Rigol DS1000Z

Findings from building SillyScoper. Everything here was observed on **one DS1104Z Plus, firmware 00.04.05.SP2**, over raw TCP on port 5555. Items marked ✓ were tried on the scope; the rest come from text tables in Rigol's firmware update file and are untested.

## Front-panel keys

`:SYSTem:KEY:PRESs <key>` presses a key. It is not in the programming guide.

| Keys | Names |
|---|---|
| Menu keys ✓ | `MEASure ACQuire STORage CURSor DISPlay UTILity HELP` |
| Channels and friends ✓ | `CH1 CH2 CH3 CH4 MATH REF LA SOURce` |
| Soft keys ✓ | `F1` … `F6`, `MPRevious`, `MNEXt` (menu page up / down) |
| Left column ✓ | `QOFF`, `QM1` … `QM6`, `QPRevious`, `QNEXt` |
| Horizontal / trigger ✓ | `HMENu`, `TMENu`, `TMODe` |
| Others in the firmware table | `TFORce`, `CLEar` |

**Knob pushes** are the knob's name with a `Z` in front:

| Push | Does | |
|---|---|---|
| `ZKFUNction` | multifunction knob: select | ✓ |
| `ZHSCale` | horizontal scale: zoom on/off | ✓ |
| `ZHPOSition`, `ZVSCale`, `ZVPOSition`, `ZTLEVel` | the other knobs | untested |

**Knob turns:** `:SYSTem:KEY:INCRease <knob>,1` and `:SYSTem:KEY:DECRease <knob>,1`, with `KFUNction`, `HSCale`, `HPOSition`, `VSCale` ✓ (`VPOSition`, `TLEVel` are in the table). One click per command whatever number you send; the number must be there.

Behaviour worth knowing:

- An unknown key name makes the scope show **"Invalid Input!"** for about two seconds. That is a handy validity test. The same message appears when a press isn't allowed, such as a fifth character in a label.
- Keys land 0.2 to 1.3 s after they are sent, also while screenshots are streaming (100 of 100 in tests with one or two programs connected). With three programs pulling screenshots at once, many presses were lost.
- Pressing a channel key while that channel's menu is showing switches the channel off, like the real key.

## Channel labels

There is no SCPI command for analog channel labels (the guide documents labels only for logic-analyzer and decoder channels). They can be set through the setup block instead.

`:SYSTem:SETup?` returns an IEEE block of **2085 bytes**; `:SYSTem:SETup <block>` loads one.

| Bytes | Content |
|---|---|
| 0–1 | `VZ` |
| 48–51 | CRC-32 (the zlib one) of bytes 68 to the end, little-endian |
| `2104 − 60·n` … +3 | label of channel *n*, 4 bytes, NUL-padded |
| `2104 − 60·n + 4` | 1 = label shown |
| `2104 − 60·n + 8` | 1 = channel on |
| 106 and 307 | Auto key locked (ignored when loading) |
| 68–71, 212–215, 2070–2076 | change on every read; not settings |

To set a label: read the block, change the bytes, recompute the CRC, send it back. ✓

- Any printable ASCII displays, not just what the on-screen keyboard offers. ✓ (`+ - . # / ~ % * @`)
- The scope takes 3 to 5 s to show it and re-applies every setting: relays click, acquisition re-arms. Settings and run/stop state are kept.
- **A stopped capture is lost.** After Single the scope triggers again and shows a new capture; after Run/Stop the traces vanish.
- **Leave menus first.** Loading a setup while **Utility → Auto Options** is open makes the scope ask *"Can't be unlocked by key, confirm lock?"* (it is about locking the Auto key; F2 cancels). Pressing `HMENu` and waiting a second before the load avoids it. Ten top-level menus were tried and are fine.

The slow alternative needs no setup load: `CHn`, `MNEXt`, `F1` (Label), `F3` (Label Edit); in the editor `F3` deletes, `F2` puts the knob on the keyboard, `ZKFUNction` enters the highlighted key, `F4` is OK; then `F1` toggles Display. The keyboard is a ring of 39 cells: a–z, 0–9, `_`, space, case switch. About 50 s for four characters.

## Screenshots

| Request | Time | Size |
|---|---|---|
| `:DISPlay:DATA? ON,OFF,BMP24` | 0.50 s | 1.15 MB |
| `:DISPlay:DATA? ON,OFF,TIFF` | 0.54 s | 47 KB |
| `:DISPlay:DATA? ON,OFF,BMP8` | 0.58 s | 385 KB |
| `:DISPlay:DATA? ON,OFF,PNG` | 0.78 s | 42 KB |
| `:DISPlay:DATA? ON,OFF,JPEG` | 3.5 s | 74 KB |

For comparison, `:SYSTem:SETup?` takes 0.02 s and an ordinary query about 1 ms.

The selected channel (the one the vertical knobs act on) has no query, but can be read from a screenshot: its number cell in the bottom bar is a solid colour (rows 461–475, starting at x = 4, 121, 238, 355).

## Other observations

- `:SYSTem:ERRor?` hung the scope's remote interface twice, each time after the scope had rejected or clamped a setting; only a power cycle brought it back. A matching DS1000Z bug was reported on EEVblog in 2017. SillyScoper never sends it.
- `:SOURce1` / `:SOURce2` commands answer on this unit even though the model name has no "-S".
- There is no remote reboot. `*RST` restores factory settings; `:SYSTem:PON` only chooses what loads at the next power-on.
