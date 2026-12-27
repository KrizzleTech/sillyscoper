# SillyScoper

**A Rigol DS1000Z oscilloscope front panel in your browser:** the live screen in the middle, and every button and knob around it clickable. One Python file, no dependencies.

<p align="center"><img src="docs/screenshot.png" alt="SillyScoper in a browser: the scope's live screen inside a drawing of its front panel, with lit channel keys and label boxes under the inputs" width="900"></p>

- **Live screen** at about 1.25 frames per second, shown pixel for pixel. Drag it into a folder, an email or another app to drop a PNG, or copy and save it.
- **Every key and knob works**, including the menu soft keys and the multifunction knob (turn and push). Lamps on the page follow the scope: Run/Stop, sweep mode, which channels are on.
- **Scales to your window.** The panel is a vector drawing, so it stays sharp at any size: show the scope's screen at its exact pixels, or fit the whole panel to the window.
- **Channel labels in one step.** The scope has no remote command for analog channel labels, and typing one on its on-screen keyboard is slow. SillyScoper sets them directly, and accepts characters the scope's own keyboard doesn't offer (`3.3V`, `+5V`).
- **Reset button** (`*RST`), with a confirmation.
- **Finds the scope** on your network, or takes its IP address.

> [!NOTE]
> Tested on one instrument: a **DS1104Z Plus, firmware 00.04.05.SP2**. Other DS1000Z / MSO1000Z models share the front panel and should mostly work; see [Compatibility](#compatibility).

## Quick start

You need Python 3.8 or newer and a scope on your network (LAN cable; on the scope: **Utility → IO Setting → LAN Conf.** shows its address).

```bash
git clone https://github.com/KrizzleTech/sillyscoper.git
```

```bash
cd sillyscoper
```

```bash
python3 sillyscoper.py
```

Your browser opens at `http://localhost:8000`. On Windows the command is `python sillyscoper.py`.

```text
python3 sillyscoper.py [scope_ip] [--port N] [--no-browser] [--version]
```

With no address it uses the last scope you picked, or searches the network. If you open `sillyscoper.html` straight from the file manager, it tells you the server isn't running and takes over by itself once it is.

## Using it

| You want to | Do this |
|---|---|
| Press a key | Click it |
| Turn a knob | Scroll over it, or click its left or right half |
| Push a knob | Click its centre |
| Label a channel | Type up to 4 characters in the box under its input, press Enter. The × hides the label |
| Keep a screenshot | Drag the screen out, press the scope's print key, or use Copy / Save (Ctrl+C / Ctrl+S; ⌘C / ⌘S on a Mac) |
| Pause the view | Space |

## Things to know before you rely on it

- **Setting a label reloads the scope's whole setup.** You will hear relays click and it takes 8 to 10 seconds. All settings survive. A **stopped capture does not**: after Single the scope captures again, after Run/Stop the screen goes blank. The page asks first when the scope is stopped.
- **Labels are firmware-specific.** They are written by editing the setup block the scope hands out (details in the [notes](docs/DS1000Z-NOTES.md)). SillyScoper checks the block's size and checksum and refuses to write anything it doesn't recognise.
- **Key presses use undocumented commands** (`:SYSTem:KEY:PRESs` and friends). They do what the physical keys do, nothing more.
- **Reset wipes the scope's settings.** It is not a reboot; the scope has no remote restart.
- **No password, local only.** The server listens on `127.0.0.1` and has no authentication. Don't expose it to a network as it is.
- **One program at a time.** The scope slows down a lot when several programs pull screenshots from it at once.

## Compatibility

| | |
|---|---|
| Tested | DS1104Z Plus, firmware 00.04.05.SP2 |
| Should work | Other DS1000Z / MSO1000Z models (same panel and command set). The panel drawing shows the 4-channel Plus model |
| Labels | Only where the setup block matches the tested layout; otherwise SillyScoper declines and says so |
| Computer | Anything with Python 3.8+ and a browser. Developed and tested on macOS only; Windows and Linux should work but are untested |

If you try it on another model or firmware, an issue saying what worked is very welcome.

## How it works

Browsers can't open raw network sockets, so `sillyscoper.py` is a small bridge: it talks SCPI to the scope on TCP port 5555, serves the page on `localhost`, and relays clicks.

| File | What it is |
|---|---|
| `sillyscoper.py` | The server: screenshots, key and knob commands, labels, discovery |
| `sillyscoper.html` | The page: panel, hotspots, lamps, label boxes |
| `scope-front.svg` | The panel drawing |
| `make-scope-front.py` | Generates the drawing (`python3 make-scope-front.py`) |
| `docs/DS1000Z-NOTES.md` | What was learned about the scope along the way |

The screen is fetched as BMP because the scope produces that fastest (0.5 s against 0.8 s for PNG), then turned into a PNG on your computer.

## What's in the notes

[docs/DS1000Z-NOTES.md](docs/DS1000Z-NOTES.md) collects findings that may help other DS1000Z projects:

- the full list of front-panel key names, including the knob pushes (`ZKFUNction`, `ZHSCale`, …)
- how to turn knobs remotely
- where channel labels live in the `:SYSTem:SETup` block, and its checksum
- how long each screenshot format takes
- a few traps (a setup load that asks to lock the Auto key, a query that hangs the scope)

## Related projects

Other open-source remotes for these scopes. I haven't used them; descriptions are their own.

- [budenga/Rigol-DS1054Z-Web-Remote-GUI](https://github.com/budenga/Rigol-DS1054Z-Web-Remote-GUI): web remote GUI and command line, with power and energy analysis
- [samiam95124/mso1104](https://github.com/samiam95124/mso1104): front-panel remote for the MSO1104Z / DS1104Z, a native program in C
- [emanuelelaface/rigol-remote](https://github.com/emanuelelaface/rigol-remote): a remote control for Rigol oscilloscopes
- [amosborne/rigol-ds1000z](https://github.com/amosborne/rigol-ds1000z): Python library and terminal interface
- [theorbtwo/rigol-ds1000z-stuff](https://github.com/theorbtwo/rigol-ds1000z-stuff): notes and snippets for the DS1000Z series

## How it was made

SillyScoper was developed with AI assistance (Anthropic's Claude), working against a real DS1104Z Plus: the code, the panel drawing and the notes were written that way, and the behaviour described here was checked on the instrument.

## Contributing

Issues and pull requests are welcome, especially reports from other models and firmware versions. Please say which scope and firmware you tested on. The code has no dependencies beyond the Python standard library; please keep it that way.

## Disclaimer

SillyScoper is an independent hobby project. It is **not affiliated with, endorsed by or supported by RIGOL Technologies**. RIGOL, UltraVision and the product names are trademarks of their owners; the panel drawing depicts the instrument only to show which control is which. The software talks to real test equipment using partly undocumented commands: use it at your own risk.

## Licence

[MIT](LICENSE)
