"""Extra tabs for the Rigol window: Data collection and Probe (diagnostics to paste back)."""
from __future__ import annotations

import os
import platform
import threading
import time

import numpy as np
from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtWidgets import QCheckBox, QLineEdit, QPlainTextEdit, QVBoxLayout, QWidget

from laserlock.core.units import eng
from laserlock.gui import widgets as W
from laserlock.settings import default_data_dir


# ---- data collection ------------------------------------------------------------------------------
class DataTab(QWidget):
    """Captures only while you run it: N captures every T seconds, each saved as a CSV with the bench
    header, plus a summary CSV (Vpp, Vrms, mean, dominant frequency — computed on the PC, so no
    extra scope queries)."""

    def __init__(self, win):
        super().__init__()
        self.win, self.hub, self.settings = win, win.hub, win.settings
        k = "ui.scope.collect"
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 10, 0, 0)
        p = W.Panel("Data collection")
        self.ch = {n: W.bind(self.settings, f"{k}.ch{n}", QCheckBox(f"CH{n}"), n == 1) for n in range(1, 5)}
        self.pts = W.bind(self.settings, f"{k}.points", W.combo([(f"{n:,}", n) for n in
                                                                (1000, 10_000, 100_000, 1_000_000)], 10_000), 10_000)
        self.every = W.bind(self.settings, f"{k}.every_s", W.EngEdit(10.0, "s"), 10.0)
        self.count = W.bind(self.settings, f"{k}.count", W.ispin(10, 1, 1_000_000), 10)
        self.save_wave = W.bind(self.settings, f"{k}.save_waveforms", QCheckBox("Save every waveform"), True)
        d0 = os.path.join(str(default_data_dir()), "scope")
        self.folder = W.bind(self.settings, f"{k}.folder", QLineEdit(d0), d0)
        p.add(W.hbox(*self.ch.values(), None))
        p.add(W.grid([W.field("Points per channel", self.pts), W.field("Every", self.every),
                      W.field("Captures", self.count)], 3))
        p.add(W.hbox(W.field("Folder", self.folder), self.save_wave, None))
        self.b_start = W.button("Start", "primary", self.start)
        self.b_stop = W.button("Stop", slot=self.stop)
        self.b_stop.setEnabled(False)
        self.pill = W.Pill("idle")
        p.add(W.hbox(self.b_start, self.b_stop, self.pill, None))
        v.addWidget(p)
        self.plot = W.plot(220, "Vpp (V)", "capture #", title="scope_collection")
        self.curves = {n: self.plot.plot(pen=W.pen(("#F5C542", "#3FD0E0", "#E05FD0", "#4F8DFF")[n - 1]),
                                         name=f"CH{n}") for n in range(1, 5)}
        v.addWidget(self.plot)
        self.log = W.LogView()
        self.log.setMaximumHeight(160)
        v.addWidget(self.log)
        v.addStretch(1)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.busy = False
        self.n_done = 0
        self.hist = {}

    def start(self):
        if not self.hub.has("scope"):
            self.log.add("DATA", "scope not connected")
            return
        self.chans = [n for n, c in self.ch.items() if c.isChecked()] or [1]
        self.run_dir = os.path.join(self.folder.text(), time.strftime("collect_%Y%m%d_%H%M%S"))
        os.makedirs(self.run_dir, exist_ok=True)
        from laserlock.datafile import CSVLog
        self.summary = CSVLog(os.path.join(self.run_dir, "summary.csv"), kind="scope data collection",
                              meta={"channels": self.chans, "points": self.pts.currentData(),
                                    "every_s": self.every.value(), "captures": self.count.value()})
        self.n_done, self.hist = 0, {n: [] for n in self.chans}
        self.b_start.setEnabled(False)
        self.b_stop.setEnabled(True)
        self.pill.set("running", "warn")
        self.log.add("DATA", f"→ {self.run_dir}")
        self._tick()
        self.timer.start(max(200, int(self.every.value() * 1000)))

    def stop(self):
        self.timer.stop()
        self.b_start.setEnabled(True)
        self.b_stop.setEnabled(False)
        self.pill.set(f"stopped · {self.n_done} captures", "idle")
        try:
            self.summary.close()
        except Exception:
            pass

    def _tick(self):
        if self.busy:
            return
        if self.n_done >= self.count.value():
            self.stop()
            self.pill.set(f"done · {self.n_done} captures", "ok")
            return
        self.busy = True
        chans, pts = list(self.chans), self.pts.currentData()

        def done(data):
            self.busy = False
            self._save(data)

        def err(e):
            self.busy = False
            self.log.add("DATA", f"capture failed: {e}")
        self.hub.call("scope", lambda d: d.capture_channels(chans, pts), done, on_error=err)

    def _save(self, data):
        self.n_done += 1
        t = np.asarray(data["time_s"])
        dt = float(t[1] - t[0]) if len(t) > 1 else 0.0
        row = {"capture": self.n_done, "time": time.strftime("%Y-%m-%dT%H:%M:%S"), "dt_s": dt}
        for n in self.chans:
            v = np.asarray(data.get(f"ch{n}_V", []))
            if len(v) < 4:
                continue
            f = np.fft.rfftfreq(len(v), dt)
            a = np.abs(np.fft.rfft((v - v.mean()) * np.hanning(len(v))))
            fpk = float(f[1:][np.argmax(a[1:])]) if len(a) > 1 else float("nan")
            row.update({f"ch{n}_vpp": float(v.max() - v.min()), f"ch{n}_vrms": float(np.sqrt(np.mean(v ** 2))),
                        f"ch{n}_mean": float(v.mean()), f"ch{n}_fpeak_hz": fpk})
            self.hist[n].append(row[f"ch{n}_vpp"])
            self.curves[n].setData(np.arange(1, len(self.hist[n]) + 1), self.hist[n])
        self.summary.write(row)
        if self.save_wave.isChecked():
            from laserlock.datafile import write_csv
            keys = list(data)
            write_csv(os.path.join(self.run_dir, f"capture_{self.n_done:05d}.csv"), keys,
                      columns=[data[k] for k in keys], kind="scope capture", meta={"capture": self.n_done})
        self.pill.set(f"{self.n_done} / {self.count.value()}", "warn")
        self.log.add("DATA", f"#{self.n_done}: " + ", ".join(
            f"CH{n} {eng(row.get(f'ch{n}_vpp', float('nan')), 'V')} pp" for n in self.chans))


# ---- probe ------------------------------------------------------------------------------------------
PROBE_QUERIES = [
    "*IDN?", "*OPT?", ":SYSTem:ERRor?", ":TRIGger:STATus?", ":TIMebase:MAIN:SCALe?", ":TIMebase:MAIN:OFFSet?",
    ":TIMebase:MODE?", ":ACQuire:TYPE?", ":ACQuire:AVERages?", ":ACQuire:MDEPth?", ":ACQuire:SRATe?",
    ":CHANnel1:DISPlay?", ":CHANnel1:SCALe?", ":CHANnel1:OFFSet?", ":CHANnel1:COUPling?", ":CHANnel1:BWLimit?",
    ":CHANnel1:PROBe?", ":CHANnel1:IMPedance?", ":CHANnel1:UNITs?", ":CHANnel1:UNIT?", ":CHANnel1:INVert?",
    ":CHANnel1:VERNier?", ":CHANnel1:LABel:CONTent?", ":TRIGger:MODE?", ":TRIGger:SWEep?", ":TRIGger:COUPling?",
    ":TRIGger:HOLDoff?", ":TRIGger:NREJect?", ":TRIGger:EDGE:SOURce?", ":TRIGger:EDGE:SLOPe?", ":TRIGger:EDGE:LEVel?",
    ":SYSTem:RCLock?", ":TIMebase:VERNier?", ":TIMebase:DELay:ENABle?", ":DISPlay:GRID?", ":DISPlay:WBRightness?",
    ":DISPlay:GRADing:TIME?", ":SYSTem:BEEPer?", ":SOURce1:FUNCtion?", ":SOURce1:FREQuency?",
    ":SOURce1:OUTPut:STATe?", ":MEASure:ITEM? VPP,CHANnel1", ":MEASure:ITEM? FREQuency,CHANnel1",
    ":WAVeform:SOURce?", ":WAVeform:MODE?", ":WAVeform:FORMat?", ":WAVeform:POINts?", ":WAVeform:PREamble?",
    ":CHANnel2:DISPlay?",
    # Math1 FFT menu (names guessed from the DHO/MHO family; a "?" reply = not this name)
    ":MATH1:DISPlay?", ":MATH1:OPERator?", ":MATH1:SOURce1?", ":MATH1:FFT:SOURce?", ":MATH1:FFT:WINDow?",
    ":MATH1:FFT:UNIT?", ":MATH1:FFT:SCALe?", ":MATH1:FFT:OFFSet?", ":MATH1:FFT:HSCale?", ":MATH1:FFT:HCENter?",
    ":MATH1:FFT:FREQuency:CENTer?", ":MATH1:FFT:FREQuency:SPAN?", ":MATH1:FFT:FREQuency:STARt?",
    ":MATH1:FFT:FREQuency:END?", ":MATH1:FFT:XTYPe?", ":MATH1:FFT:SPLit?", ":MATH1:FFT:MODE?",
    ":MATH1:FFT:SEARch:ENABle?", ":MATH1:LABel:SHOW?", ":MATH1:GRADing:ENABle?",
]


class _ProbeBridge(QObject):
    line = Signal(str)
    done = Signal()


class ProbeTab(QWidget):
    """Sends each query once, times it and reads the error queue after it. Copy the text and paste it
    back to Claude: it shows exactly which commands this scope accepts."""

    def __init__(self, win):
        super().__init__()
        self.win, self.hub = win, win.hub
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 10, 0, 0)
        v.addWidget(W.label("Runs only when you press Run. Each query is sent once with a 1.5 s timeout, then "
                            ":SYSTem:ERRor? is read; errors are cleared with *CLS. The scope's poll is paused while "
                            "it runs. Copy the result and paste it into the chat.", "info"))
        self.extra = QLineEdit()
        self.extra.setPlaceholderText("extra queries, separated by ;  (optional)")
        self.b_run = W.button("Run probe", "primary", self.run)
        self.b_write = W.button("Write test", slot=self.run_writes,
                                tip="Sends the writes the app uses (capture setup, 10 MHz reference candidates), "
                                    "each followed by the error queue; restores the original settings")
        v.addLayout(W.hbox(self.b_run, self.b_write, self.extra, W.button("Copy result", slot=self.copy), None))
        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        self.out.setStyleSheet("font-family:monospace; font-size:12px;")
        v.addWidget(self.out, 1)
        self.br = _ProbeBridge()
        self.br.line.connect(self.out.appendPlainText)
        self.br.done.connect(lambda: self.b_run.setEnabled(True))

    def copy(self):
        from PySide6.QtGui import QGuiApplication
        QGuiApplication.clipboard().setText(self.out.toPlainText())

    def run(self):
        if not self.hub.has("scope"):
            self.out.setPlainText("scope not connected")
            return
        queries = PROBE_QUERIES + [q.strip() for q in self.extra.text().split(";") if q.strip()]
        self.out.clear()
        self.b_run.setEnabled(False)
        emit = self.br.line.emit
        worker = self.hub.workers.get("scope")
        f = self.hub.found.get("scope")

        def work(d):
            import pyvisa
            io = d.io
            emit(f"# laserlock Rigol probe {time.strftime('%Y-%m-%d %H:%M:%S')}")
            emit(f"# address {getattr(f, 'address', '?')} · python {platform.python_version()} · "
                 f"pyvisa {pyvisa.__version__} · backend {type(getattr(io.inst, 'visalib', None)).__name__}")
            g = lambda a: getattr(io.inst, a, "?")
            emit(f"# timeout {g('timeout')} ms · read_term {g('read_termination')!r} · "
                 f"write_term {g('write_termination')!r} · chunk {g('chunk_size')}")
            emit(f"# driver skipped (rejected earlier): {sorted(getattr(d, '_bad', []))}")
            if worker is not None:
                worker.poll_enabled = False
            try:
                io.write("*CLS")
                for q in queries:
                    t0 = time.time()
                    try:
                        r = io.query(q, 1500)
                        res = repr(r[:120])
                    except Exception as e:
                        res = f"NO REPLY ({type(e).__name__})"
                        try:
                            io.inst.clear()
                        except Exception:
                            pass
                    ms = (time.time() - t0) * 1000
                    try:
                        err = io.query(":SYSTem:ERRor?", 1000)
                    except Exception:
                        err = "(no reply)"
                    bad = not str(err).strip().startswith(("0", "+0"))
                    emit(f"{q:<40} {ms:6.0f} ms  {res}" + (f"   ERR {err}" if bad else ""))
                    if bad:
                        io.write("*CLS")
                emit("# done")
            finally:
                if worker is not None:
                    worker.poll_enabled = True
            return True
        self.hub.call("scope", work, lambda r: self.br.done.emit(),
                      on_error=lambda e: (self.br.line.emit(f"# probe failed: {e}"), self.br.done.emit()))


# writes the app sends; {x} placeholders are filled from the scope's current settings so nothing changes
WRITE_TESTS = [
    ":STOP", ":WAVeform:SOURce CHANnel1", ":WAVeform:SOURce CHAN1", ":WAVeform:MODE MAXimum", ":WAVeform:MODE MAX",
    ":WAVeform:MODE NORMal", ":WAVeform:MODE RAW", ":WAVeform:FORMat WORD", ":WAVeform:STARt 1",
    ":WAVeform:STOP 10000", ":WAVeform:POINts 10000", ":RUN",
    ":TIMebase:MAIN:SCALe {tb}", ":CHANnel1:SCALe {ch1}", ":TRIGger:SWEep {sweep}", ":ACQuire:MDEPth {mdep}",
    # waveform writes while RUNNING (the beat-check errors) vs after STOP
    ":RUN", ":WAVeform:SOURce CHANnel2", ":WAVeform:FORMat WORD", ":STOP", "#wait",
    ":WAVeform:SOURce CHANnel2", ":WAVeform:FORMat WORD", ":WAVeform:MODE MAXimum", ":RUN",
]
RCLOCK_CANDIDATES = ["CIN", "IN", "EXT", "EXTernal", "ON", "1", "OFF", "0", "INT", "COUT", "OUT"]


def _run_writes(self):
    if not self.hub.has("scope"):
        self.out.setPlainText("scope not connected")
        return
    self.out.clear()
    self.b_write.setEnabled(False)
    emit = self.br.line.emit
    worker = self.hub.workers.get("scope")

    def work(d):
        io = d.io

        def q(c):
            try:
                return io.query(c, 1500).strip()
            except Exception as e:
                try:
                    io.inst.clear()
                except Exception:
                    pass
                return f"NO REPLY ({type(e).__name__})"

        def wr(c, back=None):
            t0 = time.time()
            try:
                io.write(c)
                time.sleep(0.05)
                err = q(":SYSTem:ERRor?")
            except Exception as e:
                err = f"write failed {e}"
            ms = (time.time() - t0) * 1000
            rb = f"  -> {back} = {q(back)!r}" if back else ""
            bad = not err.startswith(("0", "+0"))
            emit(f"WRITE {c:<38} {ms:5.0f} ms  {'ERR ' + err if bad else 'ok'}{rb}")
            if bad:
                io.write("*CLS")

        if worker is not None:
            worker.poll_enabled = False
        try:
            emit(f"# laserlock Rigol write test {time.strftime('%Y-%m-%d %H:%M:%S')}")
            io.write("*CLS")
            cur = {"tb": q(":TIMebase:MAIN:SCALe?"), "ch1": q(":CHANnel1:SCALe?"), "sweep": q(":TRIGger:SWEep?"),
                   "mdep": q(":ACQuire:MDEPth?")}
            emit(f"# current: {cur}")
            for c in WRITE_TESTS:
                if c == "#wait":
                    time.sleep(0.5)
                    emit(f"# :TRIGger:STATus? = {q(':TRIGger:STATus?')!r}")
                    continue
                wr(c.format(**cur))
            emit(f"# :WAVeform:SOURce? = {q(':WAVeform:SOURce?')!r}  :WAVeform:FORMat? = "
                 f"{q(':WAVeform:FORMat?')!r}")
            wr(":RUN")
            emit("# done")
        finally:
            if worker is not None:
                worker.poll_enabled = True
        return True
    self.hub.call("scope", work, lambda r: self.b_write.setEnabled(True),
                  on_error=lambda e: (emit(f"# write test failed: {e}"), self.b_write.setEnabled(True)))


ProbeTab.run_writes = _run_writes
