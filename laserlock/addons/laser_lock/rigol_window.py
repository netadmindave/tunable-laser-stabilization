"""Rigol MHO5104 — separate window with every notebook function.

Only one user of the scope at a time (``scope_owner``): while this window is open the OPL #2 and
Laser lock scope features are off; if one of them is still capturing when the window opens, the
window's controls stay disabled until it finishes."""
from __future__ import annotations

import os
import threading
import time

import numpy as np
from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtWidgets import (QCheckBox, QFileDialog, QGridLayout, QHBoxLayout, QLineEdit, QTabWidget,
                               QVBoxLayout, QWidget)

from .rigol_mho5104 import (AVERAGES, MEAS_ITEMS, MEMORY_DEPTHS, SECONDS_PER_DIV, VOLTS_PER_DIV, RigolMHO5104,
                            _depth_label)
from laserlock.dsp import FFT_UNITS, FFT_WINDOWS, amplitude_spectrum
from .freqmon import PRESETS, FrequencyMonitor, MonitorConfig
from . import scope_owner
from laserlock.core.units import eng
from laserlock.settings import default_data_dir
from laserlock.gui import theme as T
from laserlock.gui import widgets as W
from laserlock.gui.windows.base import InstrumentWindow


class _Bridge(QObject):
    cap = Signal(dict)
    log = Signal(str)
    done = Signal()
    owner = Signal()


class ScopeWindow(InstrumentWindow):
    ROLE = "scope"
    TITLE = "Oscilloscope — Rigol MHO5104"

    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        s = settings
        k = "ui.scope"
        # toolbar ---------------------------------------------------------------------------------
        bar = QWidget()
        bar.setObjectName("chrome")
        bar.setStyleSheet(f"QWidget#chrome{{background:{T.CHROME}; border-bottom:1px solid {T.LINE};}}")
        h = QHBoxLayout(bar)
        h.setContentsMargins(12, 8, 12, 8)
        for text, kind, fn in (("▶ Run", "ok", lambda d: d.run()), ("■ Stop", "danger", lambda d: d.stop()),
                               ("Single", "", lambda d: d.single()), ("Auto", "", lambda d: d.autoscale()),
                               ("Force trig", "", lambda d: d.force_trigger()), ("Clear", "", lambda d: d.clear_display())):
            h.addWidget(W.button(text, kind, lambda fn=fn, t=text: self.call(fn, log=t.strip("▶■ "))))
        h.addWidget(W.button("Auto V/div", slot=self.auto_vdiv,
                             tip="Set every displayed channel to the 1-2-5 step that fits its signal (~6 of 8 div)"))
        self.ck_ref = QCheckBox("Ext 10 MHz ref")
        self.ck_ref.setToolTip("Rear 10 MHz REF IN (:SYSTem:RCLock)")
        self.ck_ref.clicked.connect(self.set_ref)
        h.addWidget(self.ck_ref)
        h.addSpacing(10)
        h.addWidget(W.button("Save waveform CSV", slot=self.save_csv))
        h.addWidget(W.button("Screenshot PNG", slot=self.screenshot))
        h.addWidget(W.button("Reset scope", slot=self.reset))
        h.addStretch(1)
        self.pill = W.Pill("—")
        h.addWidget(self.pill)
        self.l_addr = W.label("", "mono")
        h.addWidget(self.l_addr)
        self.v.addWidget(bar)
        self.l_owner = W.label("", "info")
        self.l_owner.setVisible(False)
        self.v.addWidget(self.l_owner)

        body = QHBoxLayout()
        body.setContentsMargins(14, 12, 14, 14)
        body.setSpacing(14)
        self.v.addLayout(body)
        self.tabs = QTabWidget()
        body.addWidget(self.tabs, 3)
        self.tabs.addTab(self._live_tab(), "Live")
        self.tabs.addTab(self._math_tab(), "Math && FFT")
        self.tabs.addTab(self._meas_tab(), "Measurements")
        self.tabs.addTab(self._cursor_tab(), "Cursors")
        self.tabs.addTab(self._awg_tab(), "AWG")
        self.tabs.addTab(self._ltm_tab(), "Long-term stability")
        from .rigol_tabs import DataTab, ProbeTab
        self.data_tab = DataTab(self)
        self.tabs.addTab(self.data_tab, "Data collection")
        self.probe_tab = ProbeTab(self)
        self.tabs.addTab(self.probe_tab, "Probe")
        from laserlock.gui.options_panel import OptionsPanel
        self.options_panel = OptionsPanel(hub, self.ROLE, intro="Every MHO5104 setting the GUI knows. V/div and "
                                          "time/div are the 1-2-5 coarse steps; tick Fine for in-between values.")
        holder = QWidget()
        hv = QVBoxLayout(holder)
        hv.setContentsMargins(0, 10, 0, 0)
        hv.addWidget(self.options_panel)
        self.tabs.addTab(W.scroll(holder), "Setup (all options)")
        kt = "ui.windows.scope.tab"
        self.tabs.setCurrentIndex(int(self.settings.get(kt, 0) or 0))
        self.tabs.currentChanged.connect(lambda i: self.settings.set(kt, i))
        side = QWidget()
        side.setMaximumWidth(560)
        side.setMinimumWidth(500)
        sv = QVBoxLayout(side)
        sv.setContentsMargins(0, 0, 0, 0)
        sv.setSpacing(12)
        side_scroll = W.scroll(side)
        side_scroll.setMinimumWidth(580)
        body.addWidget(side_scroll, 2)
        self._gated = [bar, self.tabs, side_scroll]

        p = W.Panel("Timebase")
        self.tb_scale = W.combo([(eng(x, "s"), x) for x in SECONDS_PER_DIV], 20e-9)
        self.tb_off = W.EngEdit(0.0, "s")
        self.tb_mode = W.combo([("Y-T", "MAIN"), ("X-Y", "XY"), ("roll", "ROLL")])
        p.add(W.grid([W.field("Time / div", self.tb_scale), W.field("Position", self.tb_off),
                      W.field("Mode", self.tb_mode)], 3))
        p.add(W.hbox(W.button("Apply", "primary", self.apply_tb), None))
        sv.addWidget(p)

        p = W.Panel("Channels")
        self.ch = {}
        g = QGridLayout()
        for c, t in enumerate(("Ch", "On", "V/div", "Offset", "Cpl", "Z", "BW")):
            g.addWidget(W.label(t), 0, c)
        for n in range(1, 5):
            sw = W.label(f"● {n}")
            sw.setStyleSheet(f"color:{T.TRACE[n-1]}; font-weight:600;")
            on = QCheckBox()
            sc = W.combo([(eng(x, "V"), x) for x in VOLTS_PER_DIV], 0.2)
            of = W.EngEdit(0.0, "V")
            cp = W.combo(["DC", "AC", "GND"])
            z = W.combo([("50Ω", "FIFT"), ("1M", "OMEG")])
            bw = W.combo(["OFF", "20M"])
            for col, wdg in enumerate((sw, on, sc, of, cp, z, bw)):
                g.addWidget(wdg, n, col)
            self.ch[n] = (on, sc, of, cp, z, bw)
        p.add(g)
        p.add(W.hbox(W.button("Apply channels", "primary", self.apply_channels), W.button("Read", slot=self.read_all), None))
        sv.addWidget(p)

        p = W.Panel("Trigger")
        self.tr_sweep = W.combo(["AUTO", "NORM", "SING"])
        self.tr_src = W.combo(["CHAN1", "CHAN2", "CHAN3", "CHAN4", "EXT"])
        self.tr_slope = W.combo(["POS", "NEG", "RFAL"])
        self.tr_lvl = W.EngEdit(0.0, "V")
        self.tr_cpl = W.combo(["DC", "AC", "LFR", "HFR"])
        p.add(W.grid([W.field("Sweep", self.tr_sweep), W.field("Source", self.tr_src), W.field("Slope", self.tr_slope),
                      W.field("Level", self.tr_lvl), W.field("Coupling", self.tr_cpl)], 3))
        p.add(W.hbox(W.button("Apply", "primary", self.apply_trig), None))
        sv.addWidget(p)

        p = W.Panel("Acquire")
        self.aq_type = W.combo([("normal", "NORM"), ("average", "AVER"), ("peak", "PEAK"), ("high res", "HRES")])
        self.aq_avg = W.combo([(str(a), a) for a in AVERAGES], 4)
        self.aq_depth = W.combo([(_depth_label(d), d) for d in MEMORY_DEPTHS], 10_000)
        p.add(W.grid([W.field("Type", self.aq_type), W.field("Averages", self.aq_avg),
                      W.field("Memory depth", self.aq_depth)], 3))
        p.add(W.hbox(W.button("Apply", "primary", self.apply_acq), None))
        sv.addWidget(p)

        p = W.Panel("Nyquist setup")
        p.add(W.label("Sets sample interval, timebase and memory depth so a known beat is sampled cleanly, then "
                      "triggers on the chosen channel.", "lbl", wrap=True))
        self.ny_f = W.bind(s, f"{k}.nyq_hz", W.EngEdit(25e6, "Hz"), 25e6)
        self.ny_d = W.bind(s, f"{k}.nyq_depth", W.combo([(_depth_label(d) + (" (default)" if d == 100_000 else ""), d)
                                                          for d in MEMORY_DEPTHS[:8]], 100_000), 100_000)
        p.add(W.grid([W.field("Expected frequency", self.ny_f), W.field("Memory depth", self.ny_d)], 2))
        row = QHBoxLayout()
        for n in range(1, 5):
            b = W.button(f"CH{n}", slot=lambda n=n: self.nyquist(n))
            b.setStyleSheet(f"border-color:{T.TRACE[n-1]}; color:{T.TRACE[n-1]};")
            row.addWidget(b)
        p.add(W.field("Apply to", QWidget()))
        p.add(row)
        self.l_ny = W.label("", "mono")
        self.l_ny.setWordWrap(True)
        p.add(self.l_ny)
        self.ny_f.editingFinished.connect(self._ny_preview)
        self.ny_d.currentIndexChanged.connect(lambda *_: self._ny_preview())
        self._ny_preview()
        sv.addWidget(p)
        sv.addStretch(1)

        self.bridge = _Bridge()
        self.bridge.cap.connect(self._ltm_point)
        self.bridge.log.connect(lambda m: (self.hub.emit_log("SCOPE", m), self.ltm_log.appendPlainText(m)))
        self.bridge.done.connect(self._ltm_done)
        self.bridge.owner.connect(self._owner_changed)
        self._owner_cb = self.bridge.owner.emit          # scope_owner may call from any thread
        scope_owner.subscribe(self._owner_cb)
        self.monitor = None
        self._redraw_live()
        self._wire_sync()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._auto)
        self.timer.start(500)
        self.sync_timer = QTimer(self)
        self.sync_timer.timeout.connect(self.pull)
        self.sync_timer.start(5000)
        self._pulling = False
        self._last_auto = 0.0

    # ---- tabs ------------------------------------------------------------------------------------
    def _live_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 10, 0, 0)
        k = "ui.scope.live"
        self.lv_view = W.bind(self.settings, f"{k}.view", W.Seg(["Waveform", "FFT (computed on the PC)"]), 0)
        self.lv_view.changed.connect(lambda i: self._redraw_live())
        self.fft_win = W.bind(self.settings, f"{k}.fft_window", W.combo([("Hann", "hann"), ("Blackman", "blackman"),
                                                                        ("Flat-top", "flattop"), ("Rectangular", "rect")]),
                              "hann")
        self.fft_unit = W.bind(self.settings, f"{k}.fft_unit", W.combo([("dBV", "dBV"), ("dBm (50 Ω)", "dBm"),
                                                                       ("V rms", "Vrms")]), "dBV")
        self.fft_avg = W.bind(self.settings, f"{k}.fft_avg", W.combo([(f"{n}" if n > 1 else "off", n)
                                                                     for n in (1, 2, 4, 8, 16, 32, 64)]), 1)
        for w_ in (self.fft_win, self.fft_unit, self.fft_avg):
            w_.currentIndexChanged.connect(lambda *_: (self._fft_reset(), self._redraw_live()))
        self.fft_row = QWidget()
        fr = QHBoxLayout(self.fft_row)
        fr.setContentsMargins(0, 0, 0, 0)
        for cap, w_ in (("Window", self.fft_win), ("Units", self.fft_unit), ("Averages", self.fft_avg)):
            fr.addWidget(W.field(cap, w_))
        self.l_fft = W.label("", "mono")
        fr.addWidget(self.l_fft, 1)
        v.addLayout(W.hbox(self.lv_view, self.fft_row, None))
        self.plot = W.plot(420, "Voltage (V)", "Time (s)", title="scope")
        self.plot.setBackground("#07090C")
        self.curves = {n: self.plot.plot(pen=W.pen(T.TRACE[n - 1], 1.3), name=f"CH{n}") for n in range(1, 5)}
        for c in self.curves.values():                 # draw only what is on screen, peak-decimated
            c.setDownsampling(auto=True, method="peak")
            c.setClipToView(True)
        v.addWidget(self.plot)
        self.lv_pts = W.bind(self.settings, f"{k}.points", W.combo([(f"{n:,}", n) for n in
                                                                   (1000, 10000, 100000, 1000000)], 10000), 10000)
        self.lv_auto = W.bind(self.settings, f"{k}.auto", QCheckBox("Auto-refresh"), False)
        self.lv_every = W.bind(self.settings, f"{k}.every", W.dspin(2, 0.2, 600, 1, 0.5, "s"), 2)
        self.lv_mirror = W.bind(self.settings, f"{k}.mirror", QCheckBox("Mirror the scope screen (1 s)"), True)
        self.lv_mirror.setToolTip("Reads what the scope is displaying (screen data, the scope keeps running) and "
                                  "draws it on the same 10 × 8 division grid, with the scope's time/div and V/div")
        self.lv_mirror.toggled.connect(lambda on: self._mirror_axes())
        v.addLayout(W.hbox(self.lv_mirror, W.button("Capture displayed channels", "primary", self.capture),
                           W.field("Points", self.lv_pts), self.lv_auto, W.field("Every", self.lv_every), None))
        self.l_scales = W.label("", "mono")
        v.addWidget(self.l_scales)
        self._last_mirror = 0.0
        self._mirror_busy = False
        self.live = {}           # ch -> (t, v)
        self.fft_acc = {}        # ch -> (sum of linear power, count)
        p = W.Panel("Measurements · CH1 (quick)")
        self.quick = {}
        items = []
        for key, cap in (("frequency", "Frequency"), ("period", "Period"), ("vamp", "Vpp"), ("vrms", "Vrms"),
                         ("vavg", "Vavg"), ("rise_time", "Rise time")):
            r = W.Readout(cap)
            self.quick[key] = r
            items.append(r)
        p.add(W.grid(items, 6))
        v.addWidget(p)
        return w

    def _math_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 10, 0, 0)
        p = W.Panel("MATH channel")
        self.m_n = W.combo([1, 2, 3, 4])
        self.m_op = W.combo(["FFT", "ADD", "SUBT", "MULT", "DIV", "INTG", "DIFF", "SQRT", "ABS"])
        self.m_s1 = W.combo(["CHAN1", "CHAN2", "CHAN3", "CHAN4"])
        self.m_s2 = W.combo(["CHAN2", "CHAN1", "CHAN3", "CHAN4"])
        self.m_win = W.combo(["HANN", "RECT", "BLAC", "FLAT"])
        self.m_unit = W.combo(["DB", "VRMS"])
        self.m_cen = W.EngEdit(25e6, "Hz")
        self.m_span = W.EngEdit(20e6, "Hz")
        p.add(W.grid([W.field("MATH", self.m_n), W.field("Operator", self.m_op), W.field("Source 1", self.m_s1),
                      W.field("Source 2", self.m_s2), W.field("FFT window", self.m_win), W.field("FFT unit", self.m_unit),
                      W.field("FFT centre", self.m_cen), W.field("FFT span (sets timebase)", self.m_span)], 4))
        self.l_math = W.label("FFT span has no SCPI command on this firmware: span = MDEPth / (timebase × 20).", "info")
        p.add(self.l_math)
        p.add(W.hbox(W.button("Apply math", "primary", self.apply_math), W.button("Set span", slot=self.apply_span),
                     W.button("MATH off", slot=lambda: self.call(lambda d: d.math_display(self.m_n.currentData(), False))), None))
        v.addWidget(p)
        v.addStretch(1)
        return w

    def _meas_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 10, 0, 0)
        self.me_ch = W.combo([1, 2, 3, 4])
        v.addLayout(W.hbox(W.field("Channel", self.me_ch), W.button("Measure all", "primary", self.measure_all),
                           W.button("Log to CSV…", slot=self.measure_csv), None))
        self.t_meas = W.table(["Item", "Value"], 0)
        v.addWidget(self.t_meas)
        self.last_meas = {}
        return w

    def _cursor_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 10, 0, 0)
        self.cu_mode = W.combo(["MAN", "TRACk", "AUTO", "XY", "OFF"])
        self.l_cur = W.label("", "mono")
        self.l_cur.setWordWrap(True)
        v.addLayout(W.hbox(W.field("Mode", self.cu_mode),
                           W.button("Apply", "primary", lambda: self.call(lambda d: d.cursor_mode(self.cu_mode.currentText()))),
                           W.button("Read cursor state", slot=lambda: self.call(lambda d: d.cursor_item(), lambda r: self.l_cur.setText(str(r)))),
                           None))
        v.addWidget(W.label("Individual AX/BX/AY/BY queries are unreliable on this firmware; :CURSor:ITEM? returns "
                            "the full state as JSON.", "info"))
        v.addWidget(self.l_cur)
        v.addStretch(1)
        return w

    def _awg_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 10, 0, 0)
        self.awg_f = W.combo(["SIN", "SQU", "RAMP", "PULS", "NOIS", "DC", "ARB"])
        self.awg_hz = W.dspin(1000, 0.001, 1e9, 3, 1, "Hz")
        self.l_awg = W.label("", "mono")
        v.addLayout(W.hbox(W.field("Function", self.awg_f), W.field("Frequency", self.awg_hz),
                           W.button("Apply", "primary", self.apply_awg),
                           W.button("Read", slot=lambda: self.call(lambda d: d.get_awg(), lambda r: self.l_awg.setText(str(r)))),
                           None))
        v.addWidget(self.l_awg)
        v.addStretch(1)
        return w

    def _ltm_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 10, 0, 0)
        k = "ui.scope.ltm"
        self.lt_ch = W.bind(self.settings, f"{k}.ch", W.combo([1, 2, 3, 4]), 1)
        self.lt_f = W.bind(self.settings, f"{k}.expected_hz", W.EngEdit(100e6, "Hz"), 100e6)
        self.lt_pre = W.bind(self.settings, f"{k}.preset", W.combo([(f"{n} · {p['mdepth']/1e6:g} Mpts", n)
                                                                    for n, p in PRESETS.items()], "standard"), "standard")
        self.lt_int = W.bind(self.settings, f"{k}.interval", W.dspin(30, 1, 86400, 0, 1, "s"), 30)
        self.lt_dur = W.bind(self.settings, f"{k}.hours", W.dspin(1, 0.01, 1000, 2, 0.5, "h"), 1)
        self.lt_dir = W.bind(self.settings, f"{k}.dir", QLineEdit(os.path.join(str(default_data_dir()), "scope")), os.path.join(str(default_data_dir()), "scope"))
        self.lt_aux = W.bind(self.settings, f"{k}.aux", QCheckBox("Also record OPL #1 readings with each capture"), True)
        p = W.Panel("Long-term frequency monitor")
        p.add(W.grid([W.field("Channel", self.lt_ch), W.field("Expected", self.lt_f), W.field("Preset", self.lt_pre),
                      W.field("Interval", self.lt_int), W.field("Duration", self.lt_dur)], 5))
        p.add(W.hbox(W.field("Output folder", self.lt_dir), None))
        p.add(self.lt_aux)
        self.b_lt = W.button("Start monitor", "primary", self.start_ltm)
        self.b_lts = W.button("Stop", slot=lambda: self.monitor and self.monitor.stop())
        p.add(W.hbox(self.b_lt, self.b_lts, None))
        v.addWidget(p)
        self.lt_plot = W.plot(220, "Deviation (Hz)", "minutes", title="scope_long_term")
        self.c_lt = self.lt_plot.plot(pen=None, symbol="o", symbolSize=5, symbolBrush=T.PLOT1)
        v.addWidget(W.label("Deviation from expected (Hz) per capture", "lbl"))
        v.addWidget(self.lt_plot)
        self.ltm_log = W.LogView()
        self.ltm_log.setMaximumHeight(140)
        v.addWidget(self.ltm_log)
        self.lt_pts = ([], [])
        return w

    # ---- device ----------------------------------------------------------------------------------
    # ---- scope ownership --------------------------------------------------------------------------
    def showEvent(self, e):
        scope_owner.set_window_open(True)
        super().showEvent(e)
        self._owner_changed()

    def closeEvent(self, e):
        scope_owner.set_window_open(False)
        super().closeEvent(e)

    def _owner_changed(self):
        mine = scope_owner.window_has_scope()
        was = all(w.isEnabled() for w in self._gated)
        for w in self._gated:
            w.setEnabled(mine)
        busy = scope_owner.owner()
        self.l_owner.setText(f"{busy} is using the scope — the controls come back when it finishes"
                             if busy and not mine else "")
        self.l_owner.setVisible(bool(busy and not mine))
        if mine and not was and self.isVisible():      # got the scope back: re-read what may have changed
            self.on_devices_changed()

    def on_devices_changed(self):
        f = self.hub.found.get(self.ROLE)
        self.l_addr.setText(f.address if f else "not connected")
        if self.hub.has(self.ROLE) and scope_owner.window_has_scope():
            self.read_all()           # settings only; waveforms are captured only when you ask
            self.pull()
            self._read_setup_when_ready()

    def read_all(self):
        def done(s):
            if isinstance(s.get("timebase_scale"), float):
                W.set_combo_data(self.tb_scale, s["timebase_scale"])
            W.set_combo_data(self.tb_mode, s.get("timebase_mode"))
            if s.get("ext_ref") is not None:
                self.ck_ref.setChecked(bool(s["ext_ref"]))
            if isinstance(s.get("timebase_offset"), float):
                self.tb_off.setValue(s["timebase_offset"])
            W.set_combo_data(self.aq_depth, s.get("memory_depth"))
            W.set_combo_data(self.aq_type, s.get("acquire_type"))
            for n, c in (s.get("channels") or {}).items():
                on, sc, of, cp, z, bw = self.ch[int(n)]
                on.setChecked(bool(c.get("display")))
                if isinstance(c.get("scale_v"), float): W.set_combo_data(sc, c["scale_v"])
                if isinstance(c.get("offset_v"), float): of.setValue(c["offset_v"])
                W.set_combo_data(cp, c.get("coupling"))
                W.set_combo_data(z, c.get("impedance"))
                W.set_combo_data(bw, c.get("bwlimit"))
            tr = s.get("trigger") or {}
            W.set_combo_data(self.tr_sweep, tr.get("sweep"))
            W.set_combo_data(self.tr_src, tr.get("source"))
            W.set_combo_data(self.tr_slope, tr.get("slope"))
            try:
                self.tr_lvl.setValue(float(tr.get("level") or 0))
            except (TypeError, ValueError):
                pass
            W.set_combo_data(self.tr_cpl, tr.get("coupling"))
            self.settings.save_device_state(self.ROLE, {k: v for k, v in s.items() if isinstance(v, (int, float, str))})
        self.call(lambda d: d.snapshot(), done)

    # ---- two-way sync: GUI changes are pushed at once; front-panel changes are pulled every 5 s ------
    def _sync_map(self):
        m = {"tb_scale": self.tb_scale, "tb_offset": self.tb_off, "tb_mode": self.tb_mode,
             "trig_sweep": self.tr_sweep, "trig_source": self.tr_src, "trig_slope": self.tr_slope,
             "trig_level": self.tr_lvl, "trig_coupling": self.tr_cpl,
             "acq_type": self.aq_type, "acq_averages": self.aq_avg, "acq_mdepth": self.aq_depth}
        for n, (on, sc, of, cp, z, bw) in self.ch.items():
            m.update({f"ch{n}_display": on, f"ch{n}_scale": sc, f"ch{n}_offset": of, f"ch{n}_coupling": cp,
                      f"ch{n}_impedance": z, f"ch{n}_bwlimit": bw})
        return m

    def _wire_sync(self):
        for key, w in self._sync_map().items():
            if isinstance(w, QCheckBox):
                w.clicked.connect(lambda on, k=key: self.push(k, bool(on)))
            elif isinstance(w, W.EngEdit):
                w.editingFinished.connect(lambda k=key, w=w: self.push(k, w.value()))
            else:                                          # combo
                w.activated.connect(lambda i, k=key, w=w: self.push(k, w.itemData(i) if w.itemData(i) is not None
                                                                     else w.itemText(i)))

    def push(self, key, value):
        if not self.hub.has(self.ROLE):
            return
        self.call(lambda d: d.write_option(key, value, readback=False), log=f"{key} → {value}")

    def pull(self):
        """Read the settings shown on this window from the scope (only while the window is visible)."""
        if self._pulling or not self.isVisible() or not self.hub.has(self.ROLE) or not scope_owner.window_has_scope():
            return
        w = self.hub.workers.get(self.ROLE)
        if w is not None and not w.poll_enabled:          # probe / long-term monitor running
            return
        self._pulling = True
        keys = list(self._sync_map())

        def done(vals):
            self._pulling = False
            for k, v in vals.items():
                wd = self._sync_map().get(k)
                if wd is None or v is None or wd.hasFocus():
                    continue
                wd.blockSignals(True)
                try:
                    if isinstance(wd, QCheckBox):
                        wd.setChecked(bool(v))
                    elif isinstance(wd, W.EngEdit):
                        wd.setValue(float(v))
                    else:
                        W.set_combo_data(wd, v)
                finally:
                    wd.blockSignals(False)
        self.call(lambda d: d.read_options(keys), done)
        QTimer.singleShot(15000, lambda: setattr(self, "_pulling", False))

    def on_poll(self, d):
        st = d.get("trigger_status")
        self.pill.set(f"trig {st}" if st else "—", "ok" if st in ("TD", "AUTO", "RUN") else "idle")
        if d.get("ext_ref") is not None:
            self.ck_ref.blockSignals(True)
            self.ck_ref.setChecked(bool(d["ext_ref"]))
            self.ck_ref.blockSignals(False)

    def set_ref(self, on):
        self.call(lambda d: d.write_option("ext_ref", bool(on)), lambda v: self.ck_ref.setChecked(bool(v)),
                  log=f"10 MHz REF IN {'ON' if on else 'OFF'}")

    def auto_vdiv(self):
        def done(r):
            self.hub.emit_log("SCOPE", "auto V/div: " + (", ".join(f"CH{n} {eng(v, 'V')}/div" for n, v in r.items()
                                                                  if v) or "no displayed channel"))
            self.read_all()
        self.call(lambda d: d.autorange_displayed(), done)

    # ---- actions ----------------------------------------------------------------------------------
    def apply_tb(self):
        sc, of, mo = self.tb_scale.currentData(), self.tb_off.value(), self.tb_mode.currentData()
        self.call(lambda d: d.set_timebase(sc, of, mo), log=f"timebase {eng(sc, 's')}/div")

    def apply_channels(self):
        cfg = {n: (on.isChecked(), sc.currentData(), of.value(), cp.currentText(), z.currentData(), bw.currentText())
               for n, (on, sc, of, cp, z, bw) in self.ch.items()}

        def work(d):
            for n, (on, sc, of, cp, z, bw) in cfg.items():
                d.set_channel(n, scale_v=sc, offset_v=of, coupling=cp, bwlimit=bw, impedance=z, display=on)
        self.call(work, lambda r: self.read_all(), log="channels written")

    def apply_trig(self):
        a = (self.tr_src.currentText(), self.tr_slope.currentText(), self.tr_lvl.value(),
             self.tr_sweep.currentText(), self.tr_cpl.currentText())
        self.hub.emit_log("SCOPE", f"trigger level {eng(a[2], 'V')}")
        self.call(lambda d: d.set_trigger_edge(*a), log=f"trigger {a[0]} {a[1]} {a[2]} V {a[3]}")

    def apply_acq(self):
        t, n, md = self.aq_type.currentData(), self.aq_avg.currentData(), self.aq_depth.currentData()
        self.call(lambda d: d.set_acquire(t, n, md), log=f"acquire {t} depth {md:,}")

    def _ny_preview(self):
        plan = RigolMHO5104.plan_nyquist(self.ny_f.value(), self.ny_d.currentData() or 100_000)
        self.l_ny.setText(f"→ {eng(plan['dt_s'], 's')}/pt ({eng(plan['sample_rate'], 'S/s')})"
                          + (" capped at 4 GS/s" if plan["hardware_limited"] else "")
                          + f" · {eng(plan['total_time_s'], 's')} window · {plan['n_cycles']:,.0f} cycles")

    def nyquist(self, ch):
        f, md = self.ny_f.value(), self.ny_d.currentData()
        self.call(lambda d: d.setup_for_nyquist(f, ch, md), lambda r: self.read_all(),
                  log=f"Nyquist setup CH{ch}: {eng(f, 'Hz')}, depth {md:,}")

    def capture(self):
        chans = [n for n, (on, *_r) in self.ch.items() if on.isChecked()] or [1]
        pts = self.lv_pts.currentData()

        win = self.fft_win.currentData()

        def work(d):
            out, spec = {}, {}
            for n in chans:
                t, v, pre = d.capture_waveform(n, pts)
                out[n] = (t, v)
            d.run()
            q = {k: d.measure(k, 1) for k in self.quick}
            for n, (t, v) in out.items():           # FFT here, on the worker thread, not in the GUI
                if len(t) >= 4:
                    spec[n] = amplitude_spectrum(v, float(t[1] - t[0]), win, "Vrms")
            return out, q, spec

        def done(r):
            data, q, spec = r
            if self.lv_mirror.isChecked():          # a manual capture shows volts: mirror off
                self.lv_mirror.setChecked(False)
            self.live = data
            self._accumulate_fft(spec)
            self._redraw_live()
            for k, rd in self.quick.items():
                unit = {"frequency": "Hz", "period": "s", "vamp": "V", "vrms": "V", "vavg": "V", "rise_time": "s"}[k]
                rd.set(eng(q[k], unit) if q[k] == q[k] else None)
        self.call(work, done)

    # ---- waveform / PC FFT view -----------------------------------------------------------------
    def _fft_reset(self):
        self.fft_acc = {}

    def _accumulate_fft(self, spec=None):
        nmax = self.fft_avg.currentData() or 1
        for n, (t, v) in self.live.items():
            if len(t) < 4:
                continue
            if spec is not None and n in spec:
                f, vr = spec[n]
            else:
                f, vr = amplitude_spectrum(v, float(t[1] - t[0]), self.fft_win.currentData(), "Vrms")
            p = vr ** 2
            acc = self.fft_acc.get(n)
            if acc is None or acc[0].shape != p.shape or nmax == 1:
                self.fft_acc[n] = [p, 1, f]
            else:                               # running power average over the last nmax captures
                k = min(acc[1] + 1, nmax)
                acc[0] = acc[0] + (p - acc[0]) / k
                acc[1] = k

    def _redraw_live(self):
        fft = self.lv_view.index() == 1
        self.fft_row.setVisible(fft)
        unit = self.fft_unit.currentData()
        if fft:
            self.plot.set_labels({"dBV": "Amplitude (dBV)", "dBm": "Power (dBm)", "Vrms": "Amplitude (V)"}[unit],
                                 "Frequency (Hz)")
            self.plot.getPlotItem().getViewBox().enableAutoRange()
        elif not self.lv_mirror.isChecked():
            self.plot.set_labels("Voltage (V)", "Time (s)")
        peaks = []
        for n in range(1, 5):
            if n not in self.live:
                self.curves[n].setData([], [])
                continue
            if not fft:
                t, v = self.live[n]
                self.curves[n].setData(t, v)
                continue
            acc = self.fft_acc.get(n)
            if acc is None:
                continue
            p, cnt, f = acc
            vr = np.sqrt(p)
            y = vr if unit == "Vrms" else (20 * np.log10(np.maximum(vr, 1e-15)) if unit == "dBV"
                                           else 10 * np.log10(np.maximum(p / 50.0, 1e-30) / 1e-3))
            self.curves[n].setData(f[1:], y[1:])
            i = int(np.argmax(y[1:])) + 1
            amp = eng(y[i], "V") if unit == "Vrms" else f"{y[i]:.1f} {unit}"
            peaks.append(f"CH{n} peak {eng(f[i], 'Hz', 7)} · {amp}" + (f" · avg {cnt}" if cnt > 1 else ""))
        if fft:
            any_t = next(iter(self.live.values()), None)
            rbw = 1.0 / (any_t[0][-1] - any_t[0][0]) if any_t is not None and len(any_t[0]) > 1 else None
            self.l_fft.setText("   ".join(peaks) + (f"   bin {eng(rbw, 'Hz')}" if rbw else ""))

    def _read_setup_when_ready(self, tries=20):
        """Pull every Setup-tab option once on open (the options table is built in the background)."""
        op = getattr(self, "options_panel", None)
        if op is None:
            return
        if op.opts:
            op._pending_read = False
            op.read_all()
        elif tries > 0:
            QTimer.singleShot(500, lambda: self._read_setup_when_ready(tries - 1))

    # ---- mirror the scope screen ------------------------------------------------------------------
    def _mirror_on(self):
        return (self.lv_mirror.isChecked() and self.lv_view.index() == 0 and self.isVisible()
                and self.tabs.currentIndex() == 0 and self.hub.has(self.ROLE))

    def _mirror_axes(self):
        vb = self.plot.getPlotItem().getViewBox()
        if not self.lv_mirror.isChecked() or self.lv_view.index() != 0:
            vb.enableAutoRange()
            self.l_scales.setText("")
            return
        tb = self.tb_scale.currentData() or 1e-6
        off = self.tb_off.value()
        vb.disableAutoRange()
        vb.setRange(xRange=(off - 5 * tb, off + 5 * tb), yRange=(-4, 4), padding=0)
        self.plot.set_labels("divisions", "Time (s)")
        self.plot.getPlotItem().getAxis("left").setTickSpacing(1, 1)
        self.plot.getPlotItem().getAxis("bottom").setTickSpacing(tb, tb)
        parts = [f"time {eng(tb, 's')}/div"]
        for n, (on, sc, of, *_r) in self.ch.items():
            if on.isChecked():
                parts.append(f"CH{n} {eng(sc.currentData() or 0, 'V')}/div, offset {eng(of.value(), 'V')}")
        self.l_scales.setText("   ".join(parts))

    def _mirror(self):
        if self._mirror_busy or time.time() - self._last_mirror < 1.0:
            return
        chans = [n for n, (on, *_r) in self.ch.items() if on.isChecked()]
        if not chans:
            return
        self._last_mirror = time.time()
        self._mirror_busy = True

        def done(data):
            self._mirror_busy = False
            self._mirror_fails = 0
            self._mirror_axes()
            for n in range(1, 5):
                if n not in data:
                    self.curves[n].setData([], [])
                    continue
                t, v = data[n]
                on, sc, of, *_r = self.ch[n]
                scale = sc.currentData() or 1.0
                self.curves[n].setData(t, (v + of.value()) / scale)      # same divisions as the scope screen

        def err(e):
            self._mirror_busy = False
            self._mirror_fails = getattr(self, "_mirror_fails", 0) + 1
            if self._mirror_fails >= 2:                       # don't keep hammering a scope that refuses
                self._mirror_fails = 0
                self.lv_mirror.setChecked(False)
                self.hub.emit_log("SCOPE", f"screen mirror stopped after repeated errors: {e}")
        self.hub.call(self.ROLE, lambda d: d.screen_capture(chans), done, on_error=err)

    def _auto(self):
        if not scope_owner.window_has_scope():
            return
        if self._mirror_on():
            self._mirror()
            return
        if self.lv_auto.isChecked() and self.isVisible() and self.hub.has(self.ROLE) and \
                time.time() - self._last_auto > self.lv_every.value():
            self._last_auto = time.time()
            self.capture()

    def save_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save waveform", f"scope_{time.strftime('%Y%m%d_%H%M%S')}.csv", "CSV (*.csv)")
        if not path:
            return
        chans = [n for n, (on, *_r) in self.ch.items() if on.isChecked()] or [1]
        self.call(lambda d: d.save_waveform(path, chans), log=f"waveform → {path}")

    def screenshot(self):
        path, _ = QFileDialog.getSaveFileName(self, "Screenshot", f"scope_{time.strftime('%Y%m%d_%H%M%S')}.png", "PNG (*.png)")
        if path:
            self.call(lambda d: d.screenshot(path), log=f"screenshot → {path}")

    def reset(self):
        if W.confirm(self, "Reset scope", "Reset the MHO5104 to factory defaults?", "Reset", True):
            self.call(lambda d: d.reset(), lambda r: self.read_all(), log="*RST")

    def apply_math(self):
        a = dict(math_n=self.m_n.currentData(), operator=self.m_op.currentText(), source1=self.m_s1.currentText(),
                 source2=self.m_s2.currentText(), fft_window=self.m_win.currentText(), fft_unit=self.m_unit.currentText(),
                 fft_center_hz=self.m_cen.value() if self.m_op.currentText() == "FFT" else None)
        self.call(lambda d: d.set_math(**a), lambda errs: self.l_math.setText(f"applied · errors: {errs or 'none'}"))

    def apply_span(self):
        span = self.m_span.value()
        self.call(lambda d: d.set_math_fft_span(span), lambda r: self.l_math.setText(
            f"timebase {eng(r['timebase_s'], 's')}/div → span {eng(r['actual_span_hz'], 'Hz')}, "
            f"resolution {eng(r['freq_resolution_hz'], 'Hz')}/pt"))

    def measure_all(self):
        ch = self.me_ch.currentData()

        def done(r):
            self.last_meas = r
            self.t_meas.setRowCount(0)
            for i, (k, v) in enumerate(r.items()):
                unit = {"frequency": "Hz", "period": "s", "rise_time": "s", "fall_time": "s", "pos_width": "s",
                        "neg_width": "s"}.get(k, "V" if k.startswith("v") else "")
                W.set_row(self.t_meas, i, [k, "(no signal)" if v != v else (eng(v, unit) if unit else f"{v:.6g}")])
        self.call(lambda d: d.measure_all(ch), done)

    def measure_csv(self):
        if not self.last_meas:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Measurements", "measurements.csv", "CSV (*.csv)")
        if path:
            from laserlock.datafile import CSVLog
            log = CSVLog(path, kind="scope measurements")
            log.write({"time": time.strftime("%Y-%m-%dT%H:%M:%S"), **{k: v for k, v in self.last_meas.items()}})
            log.close()

    def apply_awg(self):
        fn, hz = self.awg_f.currentText(), self.awg_hz.value()
        self.call(lambda d: (d.set_awg_function(fn), d.set_awg_frequency(hz)), log=f"AWG {fn} {hz} Hz")

    # ---- long-term monitor ------------------------------------------------------------------------
    def start_ltm(self):
        if not self.hub.has(self.ROLE):
            return
        cfg = MonitorConfig(channel=self.lt_ch.currentData(), expected_hz=self.lt_f.value(),
                            preset=self.lt_pre.currentData(), interval_s=self.lt_int.value(),
                            duration_s=self.lt_dur.value() * 3600, out_dir=self.lt_dir.text())
        aux = None
        if self.lt_aux.isChecked() and self.hub.has("opl1"):
            opl = self.hub.device("opl1")
            aux = lambda: {"opl1_beat_mhz": opl.read_beatnote(), "opl1_error_v": opl.read_voltage("error")}
        self.monitor = FrequencyMonitor(self.hub.device(self.ROLE), cfg, aux,
                                        on_capture=self.bridge.cap.emit, on_log=self.bridge.log.emit)
        self.lt_pts = ([], [])
        self.b_lt.setEnabled(False)
        self.hub.workers[self.ROLE].poll_enabled = False

        def run():
            try:
                self.monitor.run()
            except Exception as e:
                self.bridge.log.emit(f"monitor stopped: {e}")
            self.bridge.done.emit()
        threading.Thread(target=run, daemon=True).start()

    def _ltm_point(self, rec):
        if "dev_hz" in rec:
            self.lt_pts[0].append(rec["elapsed_min"])
            self.lt_pts[1].append(rec["dev_hz"])
            self.c_lt.setData(self.lt_pts[0], self.lt_pts[1])
            self.ltm_log.appendPlainText(f"[{rec['capture']:04d}] dev {rec['dev_hz']:+.5f} ± {rec['sigma_f_hz']:.5f} Hz "
                                         f"· {rec['snr_db']:.1f} dB · xfer {rec['transfer_s']:.1f} s")

    def _ltm_done(self):
        self.b_lt.setEnabled(True)
        if self.ROLE in self.hub.workers:
            self.hub.workers[self.ROLE].poll_enabled = True
        self.ltm_log.appendPlainText(f"monitor finished · {len(self.lt_pts[0])} captures · {self.monitor.folder}")
