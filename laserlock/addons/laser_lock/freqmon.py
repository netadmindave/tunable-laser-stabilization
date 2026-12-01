"""Long-term frequency monitor on the Rigol (from the 'long term test 2' notebook cell).

Captures CHn at a fixed cadence, saves raw codes (.npz) and a running summary CSV,
and computes a sub-bin frequency estimate (Ransom quick look) per capture.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import threading
import time
from dataclasses import dataclass, asdict
from typing import Callable, Optional

import numpy as np

from laserlock.dsp import quicklook

PRESETS = {
    "survey": dict(mdepth=5_000_000, tb_s=250e-6),
    "standard": dict(mdepth=10_000_000, tb_s=500e-6),
    "deep": dict(mdepth=25_000_000, tb_s=1.25e-3),
    "deepest": dict(mdepth=50_000_000, tb_s=2.5e-3),
}


@dataclass
class MonitorConfig:
    channel: int = 1
    expected_hz: float = 100e6
    preset: str = "standard"
    interval_s: float = 30.0
    min_gap_s: float = 3.0
    duration_s: float = 3600.0
    impedance: str = "FIFT"
    coupling: str = "AC"
    fmt: str = "WORD"
    out_dir: str = "./data_scope"
    save_raw: bool = True


class FrequencyMonitor:
    def __init__(self, scope, cfg: MonitorConfig, aux_reader: Optional[Callable[[], dict]] = None,
                 on_capture: Optional[Callable[[dict], None]] = None,
                 on_log: Optional[Callable[[str], None]] = None):
        self.scope, self.cfg, self.aux = scope, cfg, aux_reader
        self.on_capture = on_capture or (lambda r: None)
        self.on_log = on_log or (lambda m: None)
        self._stop = threading.Event()
        self.records = []
        self.folder = ""

    def stop(self):
        self._stop.set()

    def start_thread(self):
        t = threading.Thread(target=self.run, daemon=True, name="FrequencyMonitor")
        t.start()
        return t

    def run(self):
        c, s = self.cfg, self.scope
        p = PRESETS[c.preset]
        self.folder = os.path.join(c.out_dir, f"freqmon_{dt.datetime.now():%Y%m%d_%H%M%S}")
        os.makedirs(self.folder, exist_ok=True)
        s.stop()
        for ch in (1, 2, 3, 4):
            s.channel_display(ch, ch == c.channel)
        s.set_channel(c.channel, impedance=c.impedance, coupling=c.coupling, offset_v=0.0,
                      probe=1, unit="VOLT", invert=False)
        s.set_timebase(p["tb_s"])
        s.set_acquire("NORM", mdepth=p["mdepth"])
        s.set_trigger_edge(f"CHAN{c.channel}", "POS", 0.0, "SING", "AC")
        acq = s.get_acquire()
        fs, md = acq["srate"], acq["mdepth"]
        manifest = dict(created=dt.datetime.now().isoformat(), config=asdict(c), sample_rate_hz=fs,
                        memory_depth=md, record_s=md / fs if fs else None)
        with open(os.path.join(self.folder, "run_manifest.json"), "w") as f:
            json.dump(manifest, f, indent=2)
        self.on_log(f"monitor → {self.folder} · {md:,} pts @ {fs/1e9:.3f} GSa/s")
        t_start, i = time.time(), 0
        summary = os.path.join(self.folder, "capture_summary.csv")
        try:
            while not self._stop.is_set():
                i += 1
                stamp = dt.datetime.now()
                t0 = time.time()
                try:
                    if not s.arm_and_wait(20):
                        raise RuntimeError("trigger timeout")
                    t, v, pre = s.capture_waveform(c.channel, md, c.fmt)
                    rec = dict(capture=i, timestamp=stamp.isoformat(),
                               elapsed_min=(time.time() - t_start) / 60, points=len(v),
                               transfer_s=time.time() - t0)
                    try:
                        f_hat, sig_f, snr = quicklook(v, pre["xincrement"], c.expected_hz)
                        rec.update(f_hz=f_hat, dev_hz=f_hat - c.expected_hz, sigma_f_hz=sig_f, snr_db=snr)
                    except Exception as e:
                        rec.update(note=f"quicklook: {e}")
                    if c.save_raw:
                        np.savez(os.path.join(self.folder, f"cap{i:04d}_{stamp:%H%M%S}.npz"),
                                 v=v.astype(np.float32), dt=pre["xincrement"], timestamp=stamp.isoformat())
                    if self.aux:
                        try:
                            rec.update(self.aux())
                        except Exception as e:
                            rec["aux_error"] = str(e)
                    self.records.append(rec)
                    keys = sorted({k for r in self.records for k in r})
                    with open(summary, "w", newline="") as f:
                        w = csv.DictWriter(f, keys)
                        w.writeheader()
                        w.writerows(self.records)
                    self.on_capture(rec)
                except Exception as e:
                    self.on_log(f"capture {i} failed: {e}")
                nxt = t_start + i * c.interval_s
                if nxt < time.time():
                    nxt = time.time() + c.min_gap_s
                if nxt >= t_start + c.duration_s:
                    break
                while time.time() < nxt and not self._stop.is_set():
                    time.sleep(0.1)
        finally:
            s.run()
        return self.records
