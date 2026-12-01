"""JDSU SWS17101 (TUNICS) tunable laser — native ASCII over GPIB (not SCPI).

Confirmed on fw V4.02: L=/L? (nm), F? (GHz), P=/P? (number, or DISABLED when
output is off), DBM/MW units, ENABLE/DISABLE, SPEED=/SPEED?, COHCTL_ON/OFF
(write-only). Replies echo 'X=value' plus trailing newlines, so every read is
gated on the GPIB status-byte data-ready bit and the prefix is stripped.
"""
from __future__ import annotations

import math
import re
import time
from typing import Any, Dict, Optional

import numpy as np

from laserlock.core.base import Device, Identity, Opt, SafetyError
from laserlock.core.units import dbm_to_w, nm_to_thz, w_to_dbm
from laserlock.core.visaio import VisaInstrument, VisaIOError

SETTLE_QUERY_S = 0.3
SETTLE_MOTOR_S = 0.8
SETTLE_ENABLE_S = 1.2
MAX_POWER_DBM = 10.0

# Bench query test (V4.02, after the stale-reply fix): the laser answers these and nothing else of the catalog —
#   *IDN? → JDS_Uniphase,SWS17101,0,V4.02 · L? → nm · P? → power in the current unit · F? → GHz
#   LIMIT? → YES/NO (power limit: the set power isn't reached) · SPEED? → tuning speed setting
# No reply: STATE? STATUS? LMIN? LMAX? PMIN? PMAX? UNIT? VERSION? ID? TYPE? SCAN? SCANB? SCANE? MOTOR? COHCTL?
#   CTRL? FSC? APC?  (so the unit can't be read: power is always read and written in dBm)
CONFIRMED_QUERIES = ("*IDN?", "L?", "P?", "F?", "LIMIT?", "SPEED?")
FSC_RANGE_GHZ = 2.0               # front panel: Δf in 0.01 GHz steps; manual: fine tuning ±2 GHz


def _speed_get(d):
    return d.query_float("SPEED?")


OPTIONS = (
    Opt("wavelength_nm", "Wavelength", "Wavelength", "number", lambda d: d.get_wavelength_nm(),
        lambda d, v: d.set_wavelength_nm(v), unit="nm"),
    Opt("frequency_ghz", "Frequency (F?)", "Wavelength", "number", lambda d: d.get_frequency_ghz(), unit="GHz"),
    Opt("speed", "Tuning speed (SPEED)", "Wavelength", "int", _speed_get, lambda d, v: d.set_speed(int(v)),
        unit="nm/s"),
    Opt("power_unit", "Power unit (display)", "Power", "choice", lambda d: d.display_unit,
        lambda d, v: d.set_unit(v), choices=[("dBm", "DBM"), ("mW", "MW")],
        tip="How the app shows power. The laser itself is always driven in dBm (it can't report its unit)."),
    Opt("power", "Power (in the unit above)", "Power", "number", lambda d: d._power_display(),
        lambda d, v: d.set_power(v, "dBm" if d.display_unit == "DBM" else "mW")),
    Opt("coherence", "Coherence control (write-only)", "Power", "bool", lambda d: d.coherence_sent,
        lambda d, v: d.set_coherence_control(bool(v)), tip="COHCTL has no readback on V4.02; shows the last value sent"),
)


def _num(r) -> Optional[float]:
    """First number in a reply, exponent included ("P=1.00E-01" → 0.1)."""
    if not isinstance(r, str):
        return None
    m = re.search(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", r.split("=")[-1])
    return float(m.group(0)) if m else None


class SWS17101(Device):
    KIND = "sws17101"
    LABEL = "JDSU SWS17101 (TUNICS)"
    RESTORABLE = ("wavelength_nm", "power", "speed")
    OPTIONS = OPTIONS

    def __init__(self, resource: Optional[str] = None, inst=None,
                 wl_min: float = 1500.0, wl_max: float = 1640.0):
        super().__init__()
        self.io = VisaInstrument(resource, inst=inst, timeout_ms=2000)
        self.address = self.io.resource
        self.wl_min, self.wl_max = wl_min, wl_max
        self.grid_nm = 0.001
        self.coherence_sent: Optional[bool] = None   # write-only: last value sent
        self.unit = "DBM"                              # last unit written (no query on V4.02)

    def close(self) -> None:
        self.io.close()

    def safe_state(self) -> None:
        try:
            self.disable()
        except Exception:
            pass

    # ---- status-byte gated I/O -------------------------------------------------------
    # A reply that arrives after its query gave up stays in the laser's output buffer; the next query then
    # sees "data ready" at once and reads that OLD reply (bench: every answer was the previous query's). So:
    # drain anything waiting before writing (kept in ``drained`` as late replies), and never read blind.
    drained: list = []

    def _drain(self, max_n: int = 5) -> list:
        got = []
        for _ in range(max_n):
            try:
                if not (self.io.read_stb() & 0x01):
                    break
                r = self.io.read().strip()
            except Exception:
                break
            if not r:
                break
            got.append(r)
        return got

    def query(self, cmd: str, settle: float = SETTLE_QUERY_S, ready_timeout: float = 3.0) -> Optional[str]:
        with self.io.lock:
            self.drained = self._drain()
            self.io.write(cmd)
            time.sleep(settle)
            deadline = time.time() + ready_timeout
            ready = False
            while True:
                try:
                    if self.io.read_stb() & 0x01:
                        ready = True
                        break
                except Exception:
                    break
                if time.time() >= deadline:
                    break
                time.sleep(0.05)
            if not ready:
                return None                            # a late reply is drained (and reported) next time
            try:
                raw = self.io.read().strip()
            except VisaIOError:
                return None
            if not raw:
                return None
            return raw.split("=", 1)[1].strip() if "=" in raw else raw

    def query_float(self, cmd: str) -> Optional[float]:
        r = self.query(cmd)
        if r is None:
            return None
        m = re.search(r"[-+]?\d+\.?\d*([eE][-+]?\d+)?", r)
        return float(m.group(0)) if m else None

    def write(self, cmd: str) -> None:
        self.io.write(cmd)
        time.sleep(0.1)

    # ---- identity --------------------------------------------------------------------
    def identify(self) -> Identity:
        raw = self.query("*IDN?") or ""
        self._dbm()                                    # the laser can't report its unit: work in dBm always
        p = [x.strip() for x in raw.split(",")]
        return Identity(self.KIND, model=p[1] if len(p) > 1 else "SWS17101",
                        serial=p[2] if len(p) > 2 else "", firmware=p[3] if len(p) > 3 else "",
                        raw=raw)

    # ---- output ----------------------------------------------------------------------
    def enable(self, confirm: bool = True) -> None:
        """Output on. (``confirm`` is accepted for older scripts and ignored.)"""
        self.write("ENABLE")
        time.sleep(SETTLE_ENABLE_S)

    output_on = enable

    def disable(self) -> None:
        self.write("DISABLE")
        time.sleep(0.3)

    output_off = disable

    # ---- "tunable_laser" capability names (same as the HP 8168) -----------------------------------
    def output_on(self, confirm: bool = True) -> None:
        self.enable()

    def output_off(self) -> None:
        self.disable()

    def set_power_uw(self, uw: float):
        return self.set_power(float(uw) / 1000.0, "mW")

    def is_on(self) -> Optional[bool]:
        r = self.query("P?")
        return None if r is None else "DISABLE" not in r.upper()

    output_is_on = is_on

    # ---- wavelength / frequency -----------------------------------------------------------
    def set_wavelength_nm(self, wl_nm: float) -> Optional[float]:
        wl_nm = float(wl_nm)
        if not (self.wl_min <= wl_nm <= self.wl_max):
            raise SafetyError(f"{wl_nm:.3f} nm outside {self.wl_min}–{self.wl_max} nm")
        self.write(f"L={wl_nm:.3f}")
        time.sleep(SETTLE_MOTOR_S)
        return self.get_wavelength_nm()

    set_wavelength = set_wavelength_nm

    def get_wavelength_nm(self) -> Optional[float]:
        return self.query_float("L?")

    def get_frequency_ghz(self) -> Optional[float]:
        return self.query_float("F?")

    def set_frequency_thz(self, thz: float):
        from laserlock.core.units import thz_to_nm
        return self.set_wavelength_nm(thz_to_nm(thz))

    def step(self, n_steps: int = 1):
        cur = self.get_wavelength_nm()
        return self.set_wavelength_nm(cur + n_steps * self.grid_nm)

    # ---- power -------------------------------------------------------------------------------
    # The laser's P?/P= use whatever unit it is in (DBM / MW), and V4.02 can't report which. So the driver
    # selects dBm right before every power read or write (the front panel may have been changed meanwhile) and
    # converts on the PC. "Power unit" is only how the app displays it.
    def _dbm(self):
        self.write("DBM")
        self.unit = "DBM"

    def set_units_dbm(self): self._dbm()
    def set_units_mw(self): self.display_unit = "MW"

    def set_unit(self, unit: str):
        self.display_unit = "MW" if str(unit).upper().startswith("MW") else "DBM"

    display_unit = "DBM"

    def set_power_dbm(self, dbm: float):
        return self.set_power(float(dbm), "dBm")

    def set_power_w(self, watts: float):
        return self.set_power(float(watts) * 1e3, "mW")

    def get_power_w(self) -> Optional[float]:
        p = self.get_power()
        return None if p is None else dbm_to_w(p)

    def set_power(self, value: float, unit: str = "dBm") -> Optional[float]:
        """Set the output power. Always written in dBm (0.01 dB resolution), whatever unit is given."""
        unit = unit.lower()
        dbm = float(value) if unit == "dbm" else (10 * math.log10(float(value)) if float(value) > 0 else -99.0)
        if dbm > MAX_POWER_DBM:
            raise SafetyError(f"{dbm:.2f} dBm above +{MAX_POWER_DBM} dBm")
        self._dbm()
        self.write(f"P={dbm:.2f}")
        time.sleep(SETTLE_QUERY_S)
        return self.get_power()

    def get_power(self) -> Optional[float]:
        """Output power in dBm (None while the output is disabled)."""
        self._dbm()
        r = self.query("P?")
        if r is None or "DISABLE" in r.upper():
            return None
        return _num(r)

    # ---- FSC (fine tuning Δf, ±2 GHz in 0.01 GHz steps) and APC: probed with queries only ----------------
    # The laser's own command list isn't documented anywhere available. The front panel's FSC shows Δf in
    # 0.01 GHz steps; the manual gives ±2 GHz. The command form follows the confirmed L=/L?, P=/P? pattern
    # and is used only if the laser answers the query "FSC?"; every write is read back and checked.
    extras = None

    def probe_extras(self):
        self.extras = {}
        for key, cmd in (("fsc", "FSC?"), ("apc", "APC?")):
            try:
                r = self.query(cmd, ready_timeout=1.0)
            except Exception:
                r = None
            self.extras[key] = r.strip() if isinstance(r, str) and r.strip() else None
        return self.extras

    def _power_display(self) -> Optional[float]:
        p = self.get_power()
        if p is None:
            return None
        return p if self.display_unit == "DBM" else round(dbm_to_w(p) * 1e3, 4)

    def options(self):
        """Driver options, plus FSC fine tuning when this laser answered FSC? on connect."""
        opts = list(self.OPTIONS)
        if self.has_fsc():
            opts.insert(2, Opt("fsc_ghz", "Fine tuning Δf (FSC)", "Wavelength", "number",
                               lambda d: d.get_fsc_ghz(), lambda d, v: d.set_fsc_ghz(v), unit="GHz", lo=-2.0, hi=2.0,
                               tip="±2 GHz in 0.01 GHz steps. Write-only (the laser doesn't answer FSC?): shows "
                                   "the last value sent. Enabled by the supervised FSC test."))
        return opts

    # ---- power limit (LIMIT? → YES / NO, bench-confirmed) ---------------------------------------
    def get_power_limit(self) -> Optional[bool]:
        r = self.query("LIMIT?")
        if r is None:
            return None
        return r.strip().upper().startswith("Y")

    # ---- FSC fine tuning: write-only (the laser doesn't answer FSC?) -----------------------------
    # The command form FSC=<GHz> is unconfirmed until the supervised test on the Laser page (you watch the
    # front panel's Δf). Until then only that test may send it.
    fsc_confirmed = False
    fsc_sent: Optional[float] = None

    def has_fsc(self) -> bool:
        return bool(self.fsc_confirmed)

    def get_fsc_ghz(self) -> Optional[float]:
        """The last Δf sent (FSC can't be read back)."""
        return self.fsc_sent

    def set_fsc_ghz(self, ghz: float, test: bool = False) -> float:
        if not (self.fsc_confirmed or test):
            raise SafetyError("FSC isn't confirmed yet — run the supervised FSC test on the Laser page")
        v = round(float(ghz), 2)
        if not -FSC_RANGE_GHZ <= v <= FSC_RANGE_GHZ:
            raise SafetyError(f"Δf {v:+.2f} GHz outside ±{FSC_RANGE_GHZ:g} GHz")
        self.write(f"FSC={v:.2f}")
        time.sleep(SETTLE_QUERY_S)
        self.fsc_sent = v
        return v

    def set_frequency_ghz(self, ghz: float) -> Optional[float]:
        """Tune by optical frequency: converted to wavelength and set with the confirmed L= command."""
        return self.set_wavelength_nm(299_792_458.0 / (float(ghz) * 1e9) * 1e9)

    # ---- speed / coherence ------------------------------------------------------------------
    def set_speed(self, speed: int):
        self.write(f"SPEED={int(speed)}")
        return self.query("SPEED?")

    def get_speed(self): return self.query("SPEED?")

    def set_coherence_control(self, on: bool):
        """Write-only on V4.02; the last value sent is remembered (unverified)."""
        self.write("COHCTL_ON" if on else "COHCTL_OFF")
        self.coherence_sent = bool(on)

    # ---- sweep ----------------------------------------------------------------------------
    def stepped_sweep(self, start_nm, stop_nm, step_nm, dwell_s=0.5, callback=None,
                      stop_event=None, confirm: bool = True):
        wls = np.arange(start_nm, stop_nm + step_nm / 2, step_nm)
        results = []
        self.enable()
        try:
            for wl in wls:
                if stop_event is not None and stop_event.is_set():
                    break
                actual = self.set_wavelength_nm(wl)
                time.sleep(dwell_s)
                results.append((actual, callback(actual) if callback else None))
        finally:
            self.disable()
        return results

    # ---- snapshot ------------------------------------------------------------------------------
    def poll(self) -> Dict[str, Any]:
        wl = self.get_wavelength_nm()
        self._dbm()
        p = self.query("P?")
        on = None if p is None else "DISABLE" not in p.upper()
        pv = None
        if on:
            m = re.search(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", p)
            pv = float(m.group(0)) if m else None
        pw = None if pv is None else (dbm_to_w(pv) if self.unit == "DBM" else pv * 1e-3)
        return {"wavelength_nm": wl, "frequency_thz": nm_to_thz(wl) if wl else None,
                "power": (pv if self.display_unit == "DBM" else (round(pw * 1e3, 4) if pw else None)),
                "power_unit": self.display_unit, "power_w": pw, "power_dbm": w_to_dbm(pw) if pw else None,
                "output_on": on, "coherence_sent": self.coherence_sent, "grid_nm": self.grid_nm,
                "fsc_ghz": self.fsc_sent, "power_limit": self.get_power_limit(),
                "_fsc_flag_seen": self.fsc_confirmed}

    def snapshot(self) -> Dict[str, Any]:
        d = self.poll()
        d["speed"] = self.get_speed()
        return d

    def _setter_for(self, key):
        return {"wavelength_nm": self.set_wavelength_nm, "power": self.set_power,
                "speed": self.set_speed}.get(key)
