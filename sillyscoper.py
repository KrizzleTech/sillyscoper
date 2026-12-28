#!/usr/bin/env python3
"""SillyScoper - live screen + front-panel control of a Rigol DS1000Z in your browser.

Browsers can't open raw TCP sockets, so this tiny bridge talks SCPI to the
scope (port 5555), serves the screen as PNGs and relays button/knob presses.

    python3 sillyscoper.py [scope_ip] [--port N] [--no-browser]

With no IP it uses the last scope you picked, or finds one on the network.
Opens http://localhost:8000 in your browser.
"""
import argparse, concurrent.futures, ipaddress, json, math, re, socket, struct, subprocess, threading, time, urllib.request, webbrowser, zlib
from collections import OrderedDict
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

__version__ = "1.0.2"
SCPI_PORT = 5555
IDLE_STOP = 5.0          # stop grabbing when no browser has polled for this long
KEEP_FRAMES = 30         # recent frames kept so a dragged image stays fetchable
BREATHER = 0.3           # pause after each screenshot: rendering one keeps the scope busy, and its own keys lag without this
HERE = Path(__file__).parent
SETTINGS = HERE / "sillyscoper.json"
STATIC = {"/": ("sillyscoper.html", "text/html; charset=utf-8"),
          "/sillyscoper.html": ("sillyscoper.html", "text/html; charset=utf-8"),
          "/index.html": ("sillyscoper.html", "text/html; charset=utf-8"),
          "/scope-front.svg": ("scope-front.svg", "image/svg+xml")}


class Scope:
    """One SCPI connection. The DS1000Z accepts several at once, so the
    screenshot loop and the front-panel controls each get their own."""

    def __init__(self, ip=None):
        self.ip, self.sock, self.buf = ip, None, b""
        self.idn = ""
        self.lock = threading.Lock()

    def set_ip(self, ip):
        with self.lock:
            self.close()
            self.ip, self.idn = ip, ""

    def _connect(self):
        if not self.ip:
            raise ConnectionError("no scope selected")
        self.sock = socket.create_connection((self.ip, SCPI_PORT), timeout=5)
        self.buf = b""
        self.idn = self._query("*IDN?")

    def close(self):
        try:
            self.sock and self.sock.close()
        finally:
            self.sock = None

    def _recv_until(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(1 << 16)
            if not chunk:
                raise ConnectionError("scope closed connection")
            self.buf += chunk

    def _write(self, cmd):
        self.sock.sendall(cmd.encode() + b"\n")

    def _query(self, cmd):
        self._write(cmd)
        while b"\n" not in self.buf:
            self._recv_until(len(self.buf) + 1)
        line, _, self.buf = self.buf.partition(b"\n")
        return line.decode().strip()

    def run(self, fn):
        """Run fn(write, query) with the connection held; reconnect once on failure."""
        with self.lock:
            for attempt in (0, 1):
                try:
                    if self.sock is None:
                        self._connect()
                    return fn(self._write, self._query)
                except (OSError, ValueError):
                    self.close()
                    if attempt or not self.ip:
                        raise

    def screenshot(self, fmt="BMP24"):
        """The screen as an image file. BMP24 is the quickest for the scope to produce (0.5 s;
        PNG takes it 0.8 s, JPEG 3.5 s), so the live view asks for that and makes the PNG here."""
        def grab(write, query):
            write(f":DISP:DATA? ON,OFF,{fmt}")       # IEEE block: #<d><len><data>\n
            self._recv_until(2)
            if self.buf[:1] != b"#":
                raise ValueError("bad block header")
            d = int(self.buf[1:2])
            self._recv_until(2 + d)
            n = int(self.buf[2:2 + d])
            self._recv_until(2 + d + n + 1)
            png = self.buf[2 + d:2 + d + n]
            self.buf = self.buf[2 + d + n + 1:]
            return png
        return self.run(grab)


# -------------------------------------------------------------- discovery --
def identify(ip, timeout=1.0):
    """*IDN? on port 5555; returns the reply or None."""
    try:
        with socket.create_connection((ip, SCPI_PORT), timeout=timeout) as s:
            s.sendall(b"*IDN?\n")
            buf = b""
            while not buf.endswith(b"\n"):
                chunk = s.recv(256)
                if not chunk:
                    break
                buf += chunk
            return buf.decode(errors="replace").strip() or None
    except OSError:
        return None


def local_ipv4():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))          # picks the LAN interface; sends nothing
            return s.getsockname()[0]
    except OSError:
        return None


def local_networks():
    """Every IPv4 network this computer sits on, as (own address, network). A scope is often on a
    different one from the internet connection (a second adapter, a shared or bridged link), so
    looking only at the default route misses it."""
    found = {}
    for cmd, pattern in ((["ifconfig"], r"inet (\d+\.\d+\.\d+\.\d+)(?: -->\s*\S+)? netmask (0x[0-9a-f]{8}|\d+\.\d+\.\d+\.\d+)"),
                         (["ip", "-o", "-4", "addr"], r"inet (\d+\.\d+\.\d+\.\d+)/(\d+)"),
                         (["ipconfig"], r"IPv4[^\n]*?: (\d+\.\d+\.\d+\.\d+)[^\n]*\n[^\n]*?: (255\.\d+\.\d+\.\d+)")):
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=3).stdout
        except (OSError, subprocess.SubprocessError):
            continue
        for ip, mask in re.findall(pattern, out):
            try:
                if mask.startswith("0x"):
                    mask = str(ipaddress.ip_address(int(mask, 16)))
                net = ipaddress.ip_network(f"{ip}/{mask}", strict=False)
            except ValueError:
                continue
            if net.is_loopback or net.is_link_local:
                continue
            if net.num_addresses > 1024:              # a big network: only search the /24 around us
                net = ipaddress.ip_network(f"{ip}/24", strict=False)
            found[ip] = net
        if found:
            break
    if not found:
        me = local_ipv4()
        if me:
            found[me] = ipaddress.ip_network(f"{me}/24", strict=False)
    return list(found.items())


def discover(scan_fallback=True):
    """Find LXI/VXI-11 instruments: ask every portmapper on each local network (UDP 111)
    where the VXI-11 core service is; instruments answer with a real port.
    If nothing answers, scan those networks for port 5555."""
    nets = local_networks()
    mine = {ip for ip, _ in nets}
    targets = ["255.255.255.255"] + [str(net.broadcast_address) for _, net in nets]
    # Sun RPC CALL: PMAPPROC_GETPORT(prog=395183 VXI-11 core, vers=1, prot=TCP)
    pkt = struct.pack(">6I", 0x5C0E5C0E, 0, 2, 100000, 2, 3) + bytes(16) + struct.pack(">4I", 395183, 1, 6, 0)
    candidates = set()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        s.settimeout(0.3)
        for t in targets:
            try:
                s.sendto(pkt, (t, 111))
            except OSError:
                pass
        end = time.time() + 1.5
        while time.time() < end:
            try:
                data, (ip, _) = s.recvfrom(1024)
            except socket.timeout:
                continue
            if len(data) >= 28 and struct.unpack(">I", data[-4:])[0]:   # non-zero port = has VXI-11
                candidates.add(ip)
    with concurrent.futures.ThreadPoolExecutor(64) as ex:
        found = {ip: idn for ip, idn in zip(candidates, ex.map(identify, candidates)) if idn}
        if not found and scan_fallback:
            hosts = sorted({str(h) for _, net in nets for h in net.hosts()} - mine, key=ipaddress.ip_address)
            for ip, idn in zip(hosts, ex.map(lambda h: identify(h, 0.4), hosts)):
                if idn:
                    found[ip] = idn
    return [{"ip": ip, "idn": idn} for ip, idn in sorted(found.items(), key=lambda kv: ipaddress.ip_address(kv[0]))]


def load_settings():
    try:
        return json.loads(SETTINGS.read_text())
    except (OSError, ValueError):
        return {}


def save_settings(**kw):
    try:
        SETTINGS.write_text(json.dumps({**load_settings(), **kw}, indent=2))
    except OSError:
        pass


# --------------------------------------------------------------- controls --
# Front-panel keys. Most use Rigol's undocumented :SYSTem:KEY:PRESs (each
# name below was verified on a DS1104Z Plus, fw 00.04.05.SP2); the rest use
# the documented SCPI equivalent.
# The names come from a table in the firmware file (DS1000ZUpdate.GEL): MPREVIOUS MNEXT QOFF
# QM1-6 QPREVIOUS QNEXT VPOSITION VSCALE HSCALE HPOSITION HMENU KFUNCTION TLEVEL TMENU TFORCE
# TMODE CLEAR, and for each knob a Z-name (ZKFUNCTION, ZHSCALE, ...) that is its push.
# Knobs turn with :SYSTem:KEY:INCRease|DECRease <knob>,1 (one click per command, whatever the number).
# A name the scope doesn't know makes it show "Invalid Input!" for about two seconds.
PRESS = {k: k for k in ["MEASure", "ACQuire", "STORage", "CURSor", "DISPlay", "UTILity",
                        "HELP", "CH1", "CH2", "CH3", "CH4", "MATH", "REF", "LA",
                        "HMENu", "TMENu", "TMODe", "F1", "F2", "F3", "F4", "F5", "F6", "SOURce",
                        "MPRevious", "MNEXt",
                        # left column: quick measurements
                        "QOFF", "QM1", "QM2", "QM3", "QM4", "QM5", "QM6", "QPRevious", "QNEXt"]}
DOCUMENTED = {"CLEAR": (":CLEar", "Clear"), "AUTO": (":AUToscale", "Auto"),
              "SINGLE": (":SINGle", "Single"), "FORCE": (":TFORce", "Force trigger")}

scope = Scope()          # screenshot connection
ctl = Scope()            # control connection
active_ch = {"n": 1}     # channel the vertical knobs act on (follows CH1-4 presses)


def si(v, unit):
    if v == 0:
        return f"0 {unit}"
    for f, p in ((1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"), (1e-6, "µ"), (1e-9, "n"), (1e-12, "p")):
        if abs(v) >= f * 0.9999:
            return f"{v / f:.4g} {p}{unit}"
    return f"{v:.3g} {unit}"


def step125(cur, steps, lo, hi):
    seq = [m * 10.0 ** e for e in range(-10, 4) for m in (1, 2, 5)]
    seq = [v for v in seq if lo * 0.999 <= v <= hi * 1.001]
    i = min(range(len(seq)), key=lambda k: abs(math.log(seq[k] / cur)))
    return seq[max(0, min(len(seq) - 1, i + steps))]


def keys(fn):
    """Run fn(write, query) for front-panel key commands between screenshots, with a short gap
    either side. With one program talking to the scope every key landed within about a second
    in tests even without this; the gap is cheap insurance for a busier scope."""
    with scope.lock:
        time.sleep(0.15)
        try:
            return ctl.run(fn)
        finally:
            time.sleep(0.25)


def press(key):
    def go(w, q):
        if key == "RUNSTOP":
            stopped = q(":TRIGger:STATus?") == "STOP"
            w(":RUN" if stopped else ":STOP")
            return "Run" if stopped else "Stop"
        if key in DOCUMENTED:
            cmd, label = DOCUMENTED[key]
            w(cmd)
            return label
        if key in PRESS:
            w(f":SYSTem:KEY:PRESs {PRESS[key]}")
            if key in ("CH1", "CH2", "CH3", "CH4"):
                active_ch["n"] = int(key[-1])
            return key
        raise KeyError(key)
    return keys(go) if key in PRESS else ctl.run(go)


def knob(name, delta=0, push=False):
    ch = active_ch["n"]

    def go(w, q):
        if name == "multi":                      # the multifunction knob: whatever the open menu makes of it
            if push:
                w(":SYSTem:KEY:PRESs ZKFUNction")
                return "Knob pushed"
            for _ in range(min(abs(delta), 20)):
                w(f":SYSTem:KEY:{'INCRease' if delta > 0 else 'DECRease'} KFUNction,1")
                time.sleep(0.12)
            return "Knob"
        if name == "vscale":
            if push:
                fine = q(f":CHANnel{ch}:VERNier?") == "1"
                w(f":CHANnel{ch}:VERNier {'OFF' if fine else 'ON'}")
                return f"CH{ch} scale: {'coarse' if fine else 'fine'}"
            cur, probe = float(q(f":CHANnel{ch}:SCALe?")), float(q(f":CHANnel{ch}:PROBe?"))
            w(f":CHANnel{ch}:SCALe {step125(cur, -delta, 1e-3 * probe, 10 * probe):g}")  # clockwise = more zoom
            return f"CH{ch} {si(float(q(f':CHANnel{ch}:SCALe?')), 'V')}/div"
        if name == "vpos":
            if push:
                w(f":CHANnel{ch}:OFFSet 0")
            else:
                scale, off = float(q(f":CHANnel{ch}:SCALe?")), float(q(f":CHANnel{ch}:OFFSet?"))
                w(f":CHANnel{ch}:OFFSet {off + delta * scale / 25:g}")
            return f"CH{ch} offset {si(float(q(f':CHANnel{ch}:OFFSet?')), 'V')}"
        if name == "hscale":
            if push:
                on = q(":TIMebase:DELay:ENABle?") == "1"
                w(f":TIMebase:DELay:ENABle {'OFF' if on else 'ON'}")
                return f"Zoom {'off' if on else 'on'}"
            cur = float(q(":TIMebase:MAIN:SCALe?"))
            w(f":TIMebase:MAIN:SCALe {step125(cur, -delta, 5e-9, 50):g}")
            return f"{si(float(q(':TIMebase:MAIN:SCALe?')), 's')}/div"
        if name == "hpos":
            if push:
                w(":TIMebase:MAIN:OFFSet 0")
            else:
                scale, off = float(q(":TIMebase:MAIN:SCALe?")), float(q(":TIMebase:MAIN:OFFSet?"))
                w(f":TIMebase:MAIN:OFFSet {off - delta * scale / 25:g}")   # clockwise = waveform right
            return f"H offset {si(float(q(':TIMebase:MAIN:OFFSet?')), 's')}"
        if name == "tlevel":
            mode = q(":TRIGger:MODE?")
            if mode not in ("EDGE", "PULS"):
                return f"Level knob works for Edge/Pulse triggers only (now {mode})"
            if push:
                w(f":TRIGger:{mode}:LEVel 0")
            else:
                src = q(f":TRIGger:{mode}:SOURce?")
                scale = float(q(f":{src}:SCALe?")) if src.startswith("CHAN") else 1.0
                lvl = float(q(f":TRIGger:{mode}:LEVel?"))
                w(f":TRIGger:{mode}:LEVel {lvl + delta * scale / 25:g}")
            return f"Trigger {si(float(q(f':TRIGger:{mode}:LEVel?')), 'V')}"
        raise KeyError(name)
    return keys(go) if name == "multi" else ctl.run(go)


def select_scope(ip):
    idn = identify(ip, 2.0)
    if not idn:
        raise ConnectionError(f"no instrument answering on {ip}:{SCPI_PORT}")
    for s in (scope, ctl):
        s.set_ip(ip)
    with lock:
        frames.clear()
        state["error"] = None
    save_settings(ip=ip)
    wake.set()
    return idn


# ------------------------------------------------------------ screenshots --
frames = OrderedDict()   # seq -> (filename, png bytes)
state = {"seq": 0, "error": None, "last_poll": 0.0, "fps": 0.0, "seen": False, "lights": {}}


def read_lights():
    """What the front-panel lamps show: sweep mode, run state, which channels are on."""
    def go(w, q):
        return {"sweep": q(":TRIGger:SWEep?"), "status": q(":TRIGger:STATus?"),
                "ch": [q(f":CHANnel{n}:DISPlay?") == "1" for n in (1, 2, 3, 4)],
                "src": [q(f":SOURce{n}:OUTPut?") == "ON" for n in (1, 2)]}
    lights = scope.run(go)
    lights["labels"] = labels_from(_read_setup(scope))     # None if the setup layout is unfamiliar
    return lights
lock = threading.Lock()
wake = threading.Event()


STRIDE = 800 * 3 + 1      # one row of the decoded screenshot: a filter byte, then 800 RGB pixels


def bmp_rows(bmp):
    """The scope's 800x480 24-bit BMP as raw rows (filter byte 0 + RGB, top row first), or None."""
    try:
        if bmp[:2] != b"BM" or struct.unpack("<iiHH", bmp[18:30]) != (800, 480, 1, 24) or struct.unpack("<I", bmp[30:34])[0]:
            return None
        start = struct.unpack("<I", bmp[10:14])[0]
        bgr = bmp[start:start + 800 * 480 * 3]
        if len(bgr) != 800 * 480 * 3:
            return None
        rgb = bytearray(len(bgr))
        rgb[0::3], rgb[1::3], rgb[2::3] = bgr[2::3], bgr[1::3], bgr[0::3]
        return b"".join(b"\0" + rgb[y * 2400:(y + 1) * 2400] for y in range(479, -1, -1))     # BMP rows run bottom-up
    except Exception:
        return None


def rows_png(raw):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 800, 480, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def decode_png(png):
    """The DS1000Z's 800x480 RGB screenshot as raw rows, or None if it isn't that plain format."""
    try:
        if png[12:16] != b"IHDR" or struct.unpack(">IIBB", png[16:26]) != (800, 480, 8, 2):
            return None
        pos, idat = 8, []
        while pos < len(png):
            n, kind = struct.unpack(">I4s", png[pos:pos + 8])
            if kind == b"IDAT":
                idat.append(png[pos + 8:pos + 8 + n])
            pos += 12 + n
        raw = zlib.decompress(b"".join(idat))
        if len(raw) != 480 * STRIDE or any(raw[y * STRIDE] for y in range(480)):   # a row uses a PNG filter
            return None
        return raw
    except Exception:
        return None


def px(raw, x, y):
    o = y * STRIDE + 1 + x * 3
    return raw[o:o + 3]


def selected_channel(raw):
    """Which channel the scope's knobs act on, read from its own screen (raw rows): that channel's
    tab in the bottom bar has a solid coloured number cell. None if no tab is highlighted."""
    if raw is None:
        return None
    for ch, x0 in enumerate((4, 121, 238, 355), start=1):
        lit = sum(1 for y in range(461, 476, 2) for x in range(x0, x0 + 16) if max(px(raw, x, y)) > 150)
        if lit > 8 * 16 * 0.6:
            return ch
    return None


# ---------------------------------------------------------- channel labels --
# The scope has no command for analog channel labels, but they are part of the setup it hands
# out with :SYSTem:SETup? and takes back with :SYSTem:SETup <block>. So: read the setup, change
# the label, fix the checksum, send it back. The scope shows it 3-5 s later. All settings and
# the run/stop state survive, but taking a setup in makes the scope re-arm for a moment. Measured:
# stopped after Single, it triggers again and shows a new capture (442 of 1200 points differed);
# stopped with Run/Stop, the traces vanish. Either way the old capture is gone: hence StoppedScope.
# Layout found by comparing setups on a DS1104Z Plus, fw 00.04.05.SP2 (2085 bytes):
#   bytes 48-51   CRC-32 of everything from byte 68 on, little-endian
#   per channel   4 label bytes (NUL-padded) then 1 byte "show label", at 2104 - 60 * channel
SETUP_LEN, LABEL_MAX = 2085, 4
LABEL_CHARS = set(map(chr, range(32, 127)))   # the scope's own keyboard offers only letters, digits, _ and space, but it draws all of
                                              # printable ASCII (checked: + - . # / ~ % * @), so "3.3V" and "+5V" work


def _label_at(ch):
    return 2104 - 60 * ch


def _setup_ok(b):
    """Is this the setup layout we know? Refuse to touch anything else."""
    return (len(b) == SETUP_LEN and b[:2] == b"VZ" and struct.unpack("<I", b[48:52])[0] == zlib.crc32(b[68:])
            and all(b[_label_at(ch) + 4] in (0, 1) for ch in (1, 2, 3, 4)))


def _read_setup(scp):
    def go(w, q):
        w(":SYSTem:SETup?")                       # IEEE block: #<d><len><data>\n
        scp._recv_until(2)
        if scp.buf[:1] != b"#":
            raise ValueError("bad block header")
        d = int(scp.buf[1:2])
        scp._recv_until(2 + d)
        n = int(scp.buf[2:2 + d])
        scp._recv_until(2 + d + n + 1)
        data, scp.buf = scp.buf[2 + d:2 + d + n], scp.buf[2 + d + n + 1:]
        return data
    return scp.run(go)


def labels_from(setup):
    """[{text, on}] for CH1-4, or None if the setup isn't the layout we know."""
    if not _setup_ok(setup):
        return None
    out = []
    for ch in (1, 2, 3, 4):
        o = _label_at(ch)
        out.append({"text": setup[o:o + 4].split(b"\0")[0].decode("ascii", "replace"), "on": setup[o + 4] == 1})
    return out


class StoppedScope(Exception):
    pass


def set_label(ch, text, force=False):
    """Show `text` as the channel's label; empty text hides the label (and keeps its text).
    On a stopped scope this would wipe the capture, so it needs force=True."""
    if ch not in (1, 2, 3, 4):
        raise ValueError("channel must be 1-4")
    if len(text) > LABEL_MAX or any(c not in LABEL_CHARS for c in text):
        raise ValueError(f"labels are up to {LABEL_MAX} plain characters (letters, digits, punctuation)")
    if not force and ctl.run(lambda w, q: q(":TRIGger:STATus?")) == "STOP":
        raise StoppedScope("The scope is stopped, and changing a label makes it re-arm. After Single it captures again, "
                           "replacing what is on screen (or losing it, if the event doesn't repeat). After Run/Stop the screen goes blank.")
    # Leave whatever menu is open first. Taking a setup in re-triggers the open menu in at least one
    # case: with Utility > Auto Options showing, the scope asks to lock the Auto key ("Can't be
    # unlocked by key, confirm lock?"). From the horizontal menu (and the other top-level menus
    # tried) nothing happens.
    keys(lambda w, q: w(":SYSTem:KEY:PRESs HMENu"))
    time.sleep(1.2)                               # keys land within about a second
    b = bytearray(_read_setup(ctl))
    if not _setup_ok(b):
        raise ValueError("this scope's setup format isn't one I know (made for DS1000Z fw 00.04.05): label not changed")
    o = _label_at(ch)
    if text:
        b[o:o + 4] = text.encode().ljust(4, b"\0")
    b[o + 4] = 1 if text else 0
    b[48:52] = struct.pack("<I", zlib.crc32(bytes(b[68:])))
    with scope.lock:                              # keep screenshots away while the scope takes the setup in
        ctl.run(lambda w, q: ctl.sock.sendall(b":SYSTem:SETup #9%09d" % len(b) + bytes(b) + b"\n"))
        time.sleep(0.5)
    return f"CH{ch} label: {text}" if text else f"CH{ch} label hidden"


def grabber():
    while True:
        if time.time() - state["last_poll"] > IDLE_STOP or not scope.ip:
            scope.close(); ctl.close()   # free the scope's sockets while nobody watches
            wake.wait(); wake.clear()
            continue
        t0 = time.time()
        try:
            raw = bmp_rows(scope.screenshot())
            if raw is not None:
                png = rows_png(raw)
            else:                                  # not the BMP we know: let the scope make the PNG
                png = scope.screenshot("PNG")
                raw = decode_png(png)
        except Exception as e:
            state["error"] = f"{type(e).__name__}: {e}"
            time.sleep(1)
            continue
        try:
            state["lights"] = read_lights()        # cheap (about 30 ms), so every frame
        except Exception:
            pass                                   # keep the last known lamps; the screenshot is what matters
        ch = selected_channel(raw)
        if ch:
            active_ch["n"] = ch                    # follow the scope when someone presses a channel key on it
        name = "Rigol_" + datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".png"
        with lock:
            state["seq"] += 1
            frames[state["seq"]] = (name, png)
            while len(frames) > KEEP_FRAMES:
                frames.popitem(last=False)
            state["error"] = None
            state["fps"] = 1 / max(time.time() - t0 + BREATHER, 1e-3)
        time.sleep(BREATHER)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def json(self, obj, code=200):
        self.send(code, json.dumps(obj).encode(), "application/json")

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in STATIC:
            fname, ctype = STATIC[path]
            return self.send(200, (HERE / fname).read_bytes(), ctype)
        if path == "/ping":                       # lets a page opened from Finder (file://) find us
            state["seen"] = True
            return self.send(200, json.dumps({"app": "sillyscoper"}).encode(), "application/json",
                             {"Access-Control-Allow-Origin": "*"})
        if path == "/latest":
            state["seen"] = True
            state["last_poll"] = time.time()
            wake.set()
            with lock:
                seq = state["seq"]
                name = frames[seq][0] if seq in frames else None
            return self.json({"seq": seq if name else 0, "name": name, "error": state["error"],
                              "idn": scope.idn, "ip": scope.ip, "ch": active_ch["n"],
                              "fps": round(state["fps"], 2), "lights": state["lights"], "version": __version__})
        if path == "/discover":
            return self.json({"scopes": discover()})
        if path.startswith("/frame/"):            # /frame/<seq>/<filename>.png
            parts = path.split("/")
            try:
                seq = int(parts[2])
            except (IndexError, ValueError):
                return self.send(400, b"bad frame", "text/plain")
            with lock:
                f = frames.get(seq)
            if not f:
                return self.send(404, b"frame expired", "text/plain")
            name, png = f
            return self.send(200, png, "image/png",
                             {"Content-Disposition": f'inline; filename="{name}"'})
        self.send(404, b"not found", "text/plain")

    def do_POST(self):
        # Browsers always send Origin on cross-site POSTs: only accept our own page.
        port = self.server.server_address[1]
        origin = self.headers.get("Origin")
        if origin and origin not in (f"http://localhost:{port}", f"http://127.0.0.1:{port}"):
            return self.send(403, b"forbidden", "text/plain")
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except ValueError:
            return self.json({"ok": False, "msg": "bad request"}, 400)
        if self.path == "/scope":
            ip = str(req.get("ip", "")).strip()
            if ip.endswith(f":{SCPI_PORT}"):           # "192.168.1.50:5555" is fine too
                ip = ip[:-len(f":{SCPI_PORT}")]
            try:
                ipaddress.ip_address(ip)
            except ValueError:
                try:
                    ip = socket.gethostbyname(ip)          # allow hostnames too
                except OSError:
                    return self.json({"ok": False, "msg": f"'{req.get('ip')}' is not an IP address or known host"}, 400)
            try:
                idn = select_scope(ip)
                return self.json({"ok": True, "msg": f"Connected to {idn.split(',')[1].strip()} at {ip}", "ip": ip})
            except Exception as e:
                return self.json({"ok": False, "msg": str(e)}, 502)
        if self.path == "/label":                  # {ch, text}; empty text hides the label
            try:
                return self.json({"ok": True, "msg": set_label(int(req.get("ch", 0)), str(req.get("text", "")), bool(req.get("force")))})
            except StoppedScope as e:
                return self.json({"ok": False, "stopped": True, "msg": str(e)}, 409)
            except ValueError as e:
                return self.json({"ok": False, "msg": str(e)}, 400)
            except Exception as e:
                return self.json({"ok": False, "msg": f"{type(e).__name__}: {e}"}, 502)
        if self.path == "/reset":                  # *RST: factory settings (the closest thing to a power cycle the scope offers remotely)
            try:
                ctl.run(lambda w, q: w("*RST"))
                return self.json({"ok": True, "msg": "Scope reset to factory settings"})
            except Exception as e:
                return self.json({"ok": False, "msg": f"{type(e).__name__}: {e}"}, 502)
        if self.path != "/control":
            return self.send(404, b"not found", "text/plain")
        try:
            if "key" in req:
                msg = press(str(req["key"]))
            elif "knob" in req:
                msg = knob(str(req["knob"]), int(req.get("delta", 0)), bool(req.get("push")))
            else:
                raise KeyError("nothing to do")
            self.json({"ok": True, "msg": msg, "ch": active_ch["n"]})
        except KeyError as e:
            self.json({"ok": False, "msg": f"unknown control {e}"}, 400)
        except Exception as e:
            self.json({"ok": False, "msg": f"{type(e).__name__}: {e}"}, 502)


def running_instance(first_port, count=20):
    """URL of a SillyScoper already serving on this computer, or None."""
    for port in range(first_port, first_port + count):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/ping", timeout=0.3) as r:
                if json.loads(r.read()).get("app") == "sillyscoper":
                    return f"http://localhost:{port}"
        except (OSError, ValueError):
            continue
    return None


def open_browser_unless_seen(url):
    """A page that is already open (and waiting for us) takes over by itself; don't add a tab."""
    if not state["seen"]:
        webbrowser.open(url)


def main():
    ap = argparse.ArgumentParser(description="Live view + remote control of a Rigol DS1000Z scope.")
    ap.add_argument("ip", nargs="?", help="scope IP (default: last used, else auto-discover)")
    ap.add_argument("--port", type=int, default=8000, help="web port (default 8000; next free one if taken)")
    ap.add_argument("--no-browser", action="store_true", help="don't open the browser")
    ap.add_argument("--version", action="version", version=f"SillyScoper {__version__}")
    args = ap.parse_args()

    already = running_instance(args.port)
    if already:
        print(f"SillyScoper is already running at {already}", flush=True)
        if not args.no_browser:
            webbrowser.open(already)
        return

    ip = args.ip or load_settings().get("ip")
    if ip and not identify(ip, 2.0):
        print(f"No scope answering at {ip}; searching the network…", flush=True)
        ip = None
    elif not ip:
        print("Searching the network for scopes…", flush=True)
    if not ip:
        found = discover()
        for f in found:
            print(f"  found {f['ip']}  {f['idn']}", flush=True)
        ip = found[0]["ip"] if len(found) == 1 else None
        if not found:
            print("  none found - enter the scope's IP in the browser.", flush=True)
        elif len(found) > 1:
            print("  several found - pick one in the browser.", flush=True)
    if ip:
        for s in (scope, ctl):
            s.set_ip(ip)
        save_settings(ip=ip)

    srv = None
    for port in range(args.port, args.port + 20):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if not srv:
        raise SystemExit(f"No free port in {args.port}-{args.port + 19}")
    url = f"http://localhost:{srv.server_address[1]}"
    threading.Thread(target=grabber, daemon=True).start()
    print(f"SillyScoper: scope {ip or '(not selected)'}  ->  {url}   (Ctrl+C to quit)", flush=True)
    if not args.no_browser:
        threading.Timer(2.0, open_browser_unless_seen, (url,)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
