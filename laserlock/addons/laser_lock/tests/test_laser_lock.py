"""Laser lock module: lasers, Rigol, beat check, laser lock sequence, scope monitor (simulated bench)."""
import pytest

import importlib.util as _ilu  # noqa: E402
import os as _os  # noqa: E402
_spec = _ilu.spec_from_file_location("_ll_features", _os.path.join(_os.path.dirname(_os.path.dirname(__file__)),
                                                                   "features.py"))
_feat = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_feat)
SCOPE_ENABLED = _feat.SCOPE_ENABLED          # the scope is out of the app: its tests are skipped

from laserlock import SafetyError


def _scope_fast(scope):
    scope.set_memory_depth(100000); scope.set_timebase_scale(20e-6)      # 500 MS/s, 2 ms record


def _comb_ok():
    return True, "comb locked (test)"


def _sws(world):
    """The SWS17101 is out of the app for now (ENABLED_LASERS) but its driver and sim are kept and tested."""
    from laserlock import discovery
    return discovery.open_found(discovery.Found("sws17101", "GPIB2::10::INSTR", "GPIB"))


def _use_sws(monkeypatch):
    """Put the SWS17101 (back) into the app for one GUI test."""
    import laserlock_addons.laser_lock as LL
    from laserlock.addonkit import REGISTRY
    monkeypatch.setattr(LL, "ENABLED_LASERS", ("sws17101",))
    monkeypatch.setattr(LL, "LASER_MODELS", ("sws",))
    monkeypatch.setattr(REGISTRY.roles["laser"], "kinds", ["sws17101"])


def _hp(world):
    """The HP 8168 is out of the app for now (ENABLED_LASERS) but its driver and sim are kept and tested."""
    from laserlock import discovery
    return discovery.open_found(discovery.Found("hp8168", "GPIB2::2::INSTR", "GPIB"))


def test_laser_grid_rounding_and_output(world):
    las = _hp(world)
    las.set_wavelength_nm(1550.123)
    assert abs(las.get_wavelength_nm() - 1550.12) < 1e-6      # HP 8168E 10 pm grid, nearest step
    las.set_wavelength_nm(1550.126)
    assert abs(las.get_wavelength_nm() - 1550.13) < 1e-6      # rounds up when that is closer
    las.output_on()                                           # no confirmation needed any more
    assert las.output_is_on()
    las.output_off()
    with pytest.raises(SafetyError):
        las.set_wavelength_nm(1600.0)                         # range limit still enforced


def test_laser_options_and_power_units(world):
    las = _hp(world)
    las.set_power_w(250e-6)
    p = las.poll()
    assert abs(p["power_w"] - 250e-6) < 1e-9 and abs(p["power_dbm"] - (-6.0206)) < 1e-3
    o = las.read_options()
    assert o["am_source"] in ("0", "1", "2") and 1474 < o["wl_min_nm"] < 1476
    las.write_option("am_freq_hz", 120e3)
    assert las.read_option("am_freq_hz") == 120e3
    las.write_option("wl_ref_set")
    assert abs(las.read_option("wl_ref_nm") - las.get_wavelength_nm()) < 1e-6
    las.close()


def test_hp8168d_is_the_laser_and_the_sws_is_out(bench):
    from laserlock.addonkit import REGISTRY
    assert REGISTRY.roles["laser"].kinds == ["hp8168"] and type(bench.laser).__name__ == "HP8168"


def test_sws_power_is_right_whatever_unit_the_front_panel_is_in(world, bench):
    """The laser starts in mW (front panel); P? answers in that unit. The driver must still read dBm."""
    las = _sws(world)
    sws = world.models["laser_sws"]
    las.output_on()
    sws.unit = "MW"                                  # someone switched the front panel to mW
    las.set_power_w(250e-6)
    assert abs(sws.p - (-6.02)) < 0.01               # written as -6.02 dBm
    sws.unit = "MW"
    p = las.poll()
    assert abs(p["power_dbm"] - (-6.02)) < 0.01 and abs(p["power_w"] - 250e-6) < 1e-7
    las.set_unit("MW")                               # display unit only
    assert abs(las.poll()["power"] - 0.25) < 1e-3 and sws.unit == "DBM"
    las.set_unit("DBM")
    las.output_off()


def test_sws_fine_tuning_fsc(world, bench):
    """FSC is write-only and locked until confirmed (the supervised test); ±2 GHz."""
    las = _sws(world)
    las.fsc_confirmed = False
    with pytest.raises(SafetyError):
        las.set_fsc_ghz(0.37)                        # not confirmed yet
    assert las.set_fsc_ghz(0.05, test=True) == 0.05 and world.models["laser_sws"].fsc == 0.05
    las.fsc_confirmed = True
    assert las.set_fsc_ghz(0.37) == 0.37 and las.get_fsc_ghz() == 0.37
    with pytest.raises(SafetyError):
        las.set_fsc_ghz(2.5)                         # ±2 GHz (manual)
    las.set_fsc_ghz(0.0)
    las.fsc_confirmed = False


def test_sws_power_limit(world, bench):
    las = _sws(world)
    las.output_on()
    las.set_power(10.0)                              # above what's available (+8.89 dBm on the bench)
    assert las.get_power_limit() is True and abs(las.get_power() - 8.89) < 0.01
    las.set_power(0.0)
    assert las.get_power_limit() is False
    las.output_off()


def test_comb_tooth():
    from laserlock_addons.laser_lock.comb_tooth import laser_sigma_hz, nearest_tooth
    frep, fceo = 100e6, 20e6
    n = 1_934_020
    nu = n * frep + fceo + 30e6
    t = nearest_tooth(nu, frep, fceo, laser_sigma_hz(nu, 0.1), measured_beat_hz=30e6)
    assert t.n == n and abs(t.offset_hz - 30e6) < 1 and t.side == "above"
    assert 120 <= t.n_uncertainty <= 130                     # ±0.1 nm ≈ ±12.5 GHz ≈ ±125 teeth
    assert abs(t.laser_hz_if_above - nu) < 1


@pytest.mark.skipif(not SCOPE_ENABLED, reason="the oscilloscope is out of the app (features.py)")
def test_rigol_generic_capture_and_nyquist_plan(bench):
    from laserlock_addons.laser_lock import RigolMHO5104
    t, v = bench.scope.capture(1)
    assert len(t) == len(v) > 100
    assert RigolMHO5104.plan_nyquist(25e6, 1_000_000)["sample_rate"] >= 50e6


@pytest.mark.skipif(not SCOPE_ENABLED, reason="the oscilloscope is out of the app (features.py)")
def test_beat_check_finds_offset_beat_with_the_scope(bench):
    from laserlock_addons.laser_lock import BeatCheckConfig, verify_beat
    bench.laser.set_wavelength_nm(1550.1)          # beat at 51.8 MHz in the simulator
    bench.laser.output_on(confirm=True)
    if getattr(bench, "scope", None) is not None:
        _scope_fast(bench.scope)
    r = verify_beat(bench.opl2, scope=bench.scope, cfg=BeatCheckConfig(source="scope", scope_channel=2), scope_name="Rigol FFT")
    assert r.found and r.source == "Rigol FFT" and abs(r.offset_hz - 1.8e6) < 0.2e6, r
    bench.laser.output_off()


def test_laser_lock_sequence_needs_the_comb(bench):
    from laserlock_addons.laser_lock import LaserLockParams, LaserLockSequence
    seq = LaserLockSequence(bench.devices, LaserLockParams(dwell_s=0.5, poll_s=0.1, servo_wait_s=0.2),
                            comb_status=lambda: (False, "comb: f_rep open"))
    assert not seq.run()
    assert seq.steps["comb"].status == "fail"
    assert not bench.laser.poll()["output_on"]                # nothing was switched on


def _lock_run(world, bench, **kw):
    """Target 51.8 MHz as given (where the sim laser beat sits at 1550.100 nm); the OPL #2 counter is blind."""
    from laserlock_addons.laser_lock import LaserLockParams, LaserLockSequence
    asked = []
    if getattr(bench, "scope", None) is not None:
        _scope_fast(bench.scope)
    world.opl2.counter_blind = True
    bench.opl2.set_target_beatnote(51.8)
    p = dict(wavelength_nm=1550.1, dwell_s=2.0, poll_s=0.1, servo_wait_s=0.2, scope_every_s=0.3,
             beat_still_s=0.5, beat_every_s=0.1, scope_span_hz=2e6,          # short gate for tests
             rail_s=0.5, invert_wait_s=0.2, off_wait_s=0.3, linewidth_n=0)
    p.update(kw)
    seq = LaserLockSequence(dict(bench.devices), LaserLockParams(**p),
                            ask=lambda q, rows=None: asked.append(q) or True, comb_status=_comb_ok)
    ok = seq.run()
    return ok, seq, asked


@pytest.mark.skipif(not SCOPE_ENABLED, reason="the oscilloscope is out of the app (features.py)")
def test_laser_lock_without_counter_beat_scope_monitors(world, bench):
    """Comb → laser → limits → servo → monitor: no counter beat, no retarget, the scope reports the FWHM."""
    from laserlock_addons.laser_lock import scope_owner
    scope_owner.reset()
    ok, seq, asked = _lock_run(world, bench)
    assert ok, [(k, s.status, s.detail) for k, s in seq.steps.items()]
    assert seq.steps["beat"].status == "done" and not any("target" in q.lower() for q in asked)   # no retarget
    assert bench.opl2.read_beatnote() < 1 and world.opl2.locked          # locked with a blind counter
    assert "FWHM" in seq.steps["monitor"].detail and scope_owner.owner() is None
    assert abs(bench.opl2.get_target_beatnote() - 51.8) < 1e-6           # target untouched
    bench.opl2.set_servo(False)
    bench.laser.output_off()


def test_beat_fwhm_on_a_synthetic_line():
    import numpy as np
    from laserlock_addons.laser_lock import beat_fwhm
    fs, n = 500e6, 200_000
    t = np.arange(n) / fs
    r = beat_fwhm(t, 0.1 * np.sin(2 * np.pi * 50.123e6 * t), 50e6, 2e6)
    df = fs / n
    assert abs(r["peak_hz"] - 50.123e6) < df and r["rbw_hz"] == 1.5 * df
    assert df <= r["fwhm_hz"] < 3 * df                                    # a pure tone: about one Hann bin wide


@pytest.mark.skipif(not SCOPE_ENABLED, reason="the oscilloscope is out of the app (features.py)")
def test_autotune_with_scope_starts_from_existing_settings(world, bench):
    from laserlock_addons.laser_lock import scope_owner
    from laserlock_addons.laser_lock.autotune import AutoTuner, TuneConfig
    scope_owner.reset()
    ok, seq, _ = _lock_run(world, bench, dwell_s=0.3)
    assert ok
    g0 = bench.opl2.get_pll_gain()
    tu = AutoTuner(bench.opl2, TuneConfig(metric="fwhm_move_scope", gains_db=[-50.0], int_corners_hz=[100.0],
                                          strategy="grid", dwell_s=0.0, averages=3, scope_channel=2),
                   scope=getattr(bench, "scope", None))
    best = tu.run()
    assert len(tu.trials) == 2 and tu.trials[0].gain_db == g0             # trial 1 = the existing settings
    x = tu.trials[0].extra
    assert {"phase_rad", "fwhm_hz", "move_hz"} <= set(x) and x["fwhm_hz"] > 0 and best is not None
    assert abs(tu.trials[0].score - 2.0) < 1e-9                           # combined score is relative to the start
    bench.opl2.set_servo(False)
    bench.laser.output_off()


def test_comb_status_file(tmp_path, settings):
    import json, time
    from laserlock_addons.laser_lock import comb_link
    path = tmp_path / "comb_status.json"
    settings.set("ui.laser.comb_status_path", str(path))
    assert comb_link.verdict(comb_link.read_status(settings))[1] == "idle"          # comb app not running
    st = {"t": time.time(), "connected": {"opl1": True, "fpga": True, "ffc": True},
          "ffc": {"mode_locked": True}, "opl1": {"frep_locked": True},
          "fpga": {"ceo_locked": True, "ceo_ref_hz": 21.4e6, "ceo_phase_rad": 0.4}, "comb_locked": True}
    path.write_text(json.dumps(st))
    ok, note = comb_link.comb_locked(settings)
    assert ok and "0.40 rad" in note and comb_link.fceo_hz(settings) == 21.4e6
    st.update(comb_locked=False, opl1={"frep_locked": False}, t=time.time())
    path.write_text(json.dumps(st))
    ok, note = comb_link.comb_locked(settings)
    assert not ok and "f_rep open" in note
    st.update(t=time.time() - 60, comb_locked=True)
    path.write_text(json.dumps(st))
    assert comb_link.verdict(comb_link.read_status(settings))[1] == "warn"          # stale
def test_rigol_open_clears_and_retries():
    from laserlock_addons.laser_lock import RigolMHO5104

    class Inst:
        timeout, resource_name = 5000, "USB0::X::INSTR"
        def __init__(self): self.log, self.fail = [], 1
        def clear(self): self.log.append("clear")
        def write(self, c):
            if self.fail:
                self.fail -= 1
                raise OSError("VI_ERROR_NCIC")
            self.log.append(c)
    i = Inst()
    RigolMHO5104("USB0::X::INSTR", inst=i)
    assert i.log == ["clear", "clear", "*CLS"]


def test_railed_servo_is_broken_and_relocked(world, bench):
    """Servo already on and railed (integrator wound up): the servo step breaks the lock, then it locks."""
    bench.laser.set_wavelength_nm(1550.1)
    bench.laser.output_on()
    bench.opl2.set_target_beatnote(50.0)          # beat 1.8 MHz away: servo on rails
    bench.opl2.set_servo(True)
    bench.opl2.set_target_beatnote(51.8)          # now in range, but a railed servo won't capture by itself
    assert not world.opl2.locked
    ok, seq, _ = _lock_run(world, bench, dwell_s=0.5)
    assert ok and world.opl2.locked and seq.steps["beat"].status == "done", seq.steps["beat"].detail   # broken
    # first (servo off), the beat checked, then locked
    bench.opl2.set_servo(False)
    bench.laser.output_off()


def test_rail_that_wont_clear_gives_up_with_servo_off(world, bench, monkeypatch):
    ok, seq, _ = _lock_run(world, bench, dwell_s=0.5, rail_relocks=1, break_wait_s=0.1)
    assert ok
    bench.opl2.set_servo(False)
    from laserlock_addons.laser_lock import LaserLockParams, LaserLockSequence
    bench.opl2.set_target_beatnote(50.0)          # can never lock here
    seq = LaserLockSequence(dict(bench.devices), LaserLockParams(dwell_s=0.5, poll_s=0.1, servo_wait_s=0.2,
                                                                 rail_relocks=1, break_wait_s=0.1, rail_s=0.5,
                                                                 invert_wait_s=0.2, off_wait_s=0.3,
                                                                 beat_still_s=0.5, beat_every_s=0.1,
                                                                 scope_span_hz=20e6),
                            comb_status=_comb_ok)
    assert not seq.run()
    d = seq.steps["servo"].detail                 # railed with PLLINVT off and on: not lockable here
    assert "both PLL polarities" in d and "servo left OFF" in d and not bench.opl2.servo_on(), d
    bench.laser.output_off()


def test_laser_setpoint_ranges(world, bench):
    from laserlock_addons.laser_lock import laser_setpoints as sp
    assert sp.check(1550.1, 500e-6) == {}
    ch = sp.check(1549.8, 100e-6)
    assert ch["wavelength_nm"][1] == 1550.0 and ch["power_w"][1] == 1e-3
    assert set(sp.check(1550.3, 1.2e-3)) == {"wavelength_nm", "power_w"}
    bench.laser.output_on()                          # the SWS reads power only with the output on
    bench.laser.set_wavelength_nm(1560.0)
    bench.laser.set_power_w(50e-6)
    sp.apply(bench.laser, sp.check(bench.laser.get_wavelength_nm(), bench.laser.get_power_w()))
    assert abs(bench.laser.get_wavelength_nm() - 1550.0) < 1e-6 and abs(bench.laser.get_power_w() - 1e-3) < 1e-9
    bench.laser.output_off()


def test_instrument_held_by_lab_tools_is_refused(world):
    """Claims are shared with Lab Tools: a live claim from another process blocks opening and probing."""
    import json, os, subprocess, sys
    from laserlock import discovery
    from laserlock.core import claims
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    addr = "GPIB2::2::INSTR"
    try:
        claims._path(addr).write_text(json.dumps({"app": "Lab Tools", "pid": other.pid, "address": addr}))
        try:
            discovery.open_found(discovery.Found("hp8168", addr, "GPIB"))
            assert False, "should have been refused"
        except claims.InUse as e:
            assert e.app == "Lab Tools"
        assert all(f.address != addr for f in discovery.scan_all().found)
    finally:
        other.kill(); other.wait()
    assert claims.holder(addr) is None


def test_spectrum_fwhm_on_a_synthetic_line():
    import numpy as np
    from laserlock_addons.laser_lock.beat_check import spectrum_fwhm
    f = np.linspace(49e6, 51e6, 601)
    p = -20 - 10 * np.log10(1 + ((f - 50.1e6) / 50e3) ** 2)          # Lorentzian, FWHM 100 kHz
    r = spectrum_fwhm(f, p, 50e6, 2e6, rbw_hz=10e3)
    assert abs(r["peak_hz"] - 50.1e6) < 5e3 and abs(r["fwhm_hz"] - 100e3) < 8e3 and r["level_dbm"] > -20.1


def test_lock_with_the_spectrum_analyzer_as_beat_instrument(world, bench):
    """Same lock, monitored by the HP 8563E instead of the Rigol."""
    from laserlock_addons.laser_lock import scope_owner
    scope_owner.reset()
    ok, seq, _ = _lock_run(world, bench, beat_role="sa", scope_every_s=0.5)
    assert ok, [(k, s.status, s.detail) for k, s in seq.steps.items()]
    d = seq.steps["monitor"].detail
    assert "spectrum analyzer FWHM" in d, d
    bench.opl2.set_servo(False)
    bench.laser.output_off()


def test_autotune_fwhm_with_the_spectrum_analyzer(world, bench):
    from laserlock_addons.laser_lock import scope_owner
    from laserlock_addons.laser_lock.autotune import AutoTuner, TuneConfig
    scope_owner.reset()
    ok, seq, _ = _lock_run(world, bench, dwell_s=0.3)
    assert ok
    tu = AutoTuner(bench.opl2, TuneConfig(metric="fwhm_scope", gains_db=[-50.0], int_corners_hz=[100.0],
                                          strategy="grid", dwell_s=0.0, averages=3), scope=bench.sa)
    best = tu.run()
    assert best is not None and len(tu.trials) == 2 and tu.trials[0].extra["fwhm_hz"] > 0
    bench.opl2.set_servo(False)
    bench.laser.output_off()


def test_beat_gate_waits_until_near_and_steady(world, bench):
    """Target 50 MHz while the beat sits at 51.8: within 10 MHz → the gate passes after the still time;
    a 10 kHz 'near' window can't be met → it times out and the servo stays off."""
    from laserlock_addons.laser_lock import scope_owner
    scope_owner.reset()
    ok, seq, _ = _lock_run(world, bench, beat_still_s=1.0, scope_span_hz=20e6)
    assert ok and seq.steps["beat"].status == "done", seq.steps["beat"].detail
    bench.opl2.set_servo(False)
    ok, seq, _ = _lock_run(world, bench, beat_near_hz=10.0, beat_timeout_s=1.5)
    assert not ok and seq.steps["beat"].status == "fail" and not bench.opl2.servo_on()
    bench.laser.output_off()


def test_beat_on_the_other_side_inverts_the_pll(world, bench):
    """Beat below the tooth: the servo rails with PLLINVT OFF, so the lock inverts the PLL and locks."""
    from laserlock_addons.laser_lock import scope_owner
    scope_owner.reset()
    world.opl2.needs_invert = True
    bench.opl2.set_pll_invert(False)
    try:
        ok, seq, _ = _lock_run(world, bench)
        assert ok, [(k, s.status, s.detail) for k, s in seq.steps.items()]
        assert "PLL invert ON" in seq.steps["servo"].detail and world.opl2.locked
    finally:
        world.opl2.needs_invert = False
        bench.opl2.set_servo(False)
        bench.opl2.set_pll_invert(False)
        bench.laser.output_off()


def test_sws_query_test_tab(world, tmp_path, monkeypatch):
    """The query-test tab sends only queries and records what the (simulated) SWS answers."""
    import time
    from PySide6.QtWidgets import QApplication
    from laserlock import discovery
    from laserlock.gui.main_window import MainWindow
    from laserlock.settings import Settings
    app = QApplication.instance() or QApplication([])

    def pump(sec, until=lambda: False):
        t = time.time()
        while time.time() - t < sec and not until():
            app.processEvents()
            time.sleep(0.01)
    _use_sws(monkeypatch)
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    win = MainWindow(s, simulated=True)
    res = discovery.assign_roles(discovery.scan_all(), {})
    win.connect_found({"laser": res.assignments["laser"]}, res)
    pump(6, lambda: win.hub.has("laser"))
    qt = win.pages["laser"].query_test
    qt.e_settle.setValue(0.0)
    qt.e_ready.setValue(0.3)
    sent = []
    sws = world.models["laser_sws"]
    orig = sws.handle
    sws.handle = lambda c: (sent.append(c), orig(c))[1]
    qt.run(all_rows=True)
    pump(30, lambda: qt.b_run.isEnabled() and "queries sent" in qt.l_sum.text())
    rows = {qt.t.item(r, 0).text(): (qt.t.item(r, 1).text(), qt.t.item(r, 3).text()) for r in range(qt.t.rowCount())}
    assert rows["*IDN?"][1] == "answered" and "SWS17101" in rows["*IDN?"][0]
    assert rows["L?"][1] == "answered" and rows["LIMIT?"][1] == "answered"
    assert rows["FSC?"][1] == "no reply"                   # like the bench laser (V4.02)
    assert rows["TYPE?"][1] == "no reply"                   # the sim doesn't know it, like a real unknown query
    # nothing but queries went to the laser (DBM is the background poll selecting dBm before reading power)
    assert all(c.endswith("?") or c == "DBM" for c in sent), sorted(set(sent))
    qt.e_add.setText("lmin")                                 # not a query → refused
    qt.add()
    assert "LMIN" not in qt.queries()
    qt.copy()
    assert "FSC?" in app.clipboard().text() and "LIMIT?" in app.clipboard().text()
    win.close()
    pump(0.3)


def test_to_dbm_and_linewidth_procedure(world, bench):
    """LIN screens return volts or watts; the linewidth procedure works in dB on power."""
    from laserlock_addons.laser_lock.beat_check import measure_linewidth_sa, to_dbm
    assert abs(to_dbm([0.2236], "V")[0]) < 0.01 and to_dbm([1e-3], "W")[0] == 0.0          # RL 223.6 mV = 0 dBm
    bench.laser.set_wavelength_nm(1550.1)
    bench.laser.output_on()
    sa = bench.sa
    sa.set_scale("lin")                                   # like the bench: LIN screen
    r = measure_linewidth_sa(sa, 50e6, n=5)
    assert abs(r["center_hz"] - 51.8e6) < 0.3e6 and 0 < r["fwhm_hz"] < 2e6 and r["sweeps"] == 5
    assert sa.get_scale() == "log" and "power average of 5 sweeps" in r["writeup"]
    assert r["fwhm_maxhold_hz"] >= r["fwhm_hz"] * 0.9
    bench.laser.output_off()


def test_lock_reports_the_linewidth(world, bench):
    from laserlock_addons.laser_lock import scope_owner
    scope_owner.reset()
    ok, seq, _ = _lock_run(world, bench, beat_role="sa", linewidth_n=3)
    assert ok and "linewidth" in seq.steps["monitor"].detail, seq.steps["monitor"].detail
    bench.opl2.set_servo(False)
    bench.laser.output_off()


def test_sws_stale_reply_is_drained_not_read(world):
    """Bench bug: a late reply left in the buffer was read as the answer to the next query."""
    las = _sws(world)
    wl = las.get_wavelength_nm()
    las.io.inst._pending.append("P=DISABLED")          # a P? answer that arrived late
    got = las.query("L?")
    assert las.drained == ["P=DISABLED"]               # drained and kept as a late reply…
    assert abs(float(got) - wl) < 1e-6                 # …and L? got its own answer


def test_query_test_files_late_replies_on_their_row(world, tmp_path, monkeypatch):
    import time
    from PySide6.QtWidgets import QApplication
    from laserlock import discovery
    from laserlock.gui.main_window import MainWindow
    from laserlock.settings import Settings
    app = QApplication.instance() or QApplication([])

    def pump(sec, until=lambda: False):
        t = time.time()
        while time.time() - t < sec and not until():
            app.processEvents()
            time.sleep(0.01)
    _use_sws(monkeypatch)
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    win = MainWindow(s, simulated=True)
    res = discovery.assign_roles(discovery.scan_all(), {})
    win.connect_found({"laser": res.assignments["laser"]}, res)
    pump(6, lambda: win.hub.has("laser"))
    d = win.hub.device("laser")
    inst = d.io.inst
    orig, orig_q = inst.write, d.query

    def slow_write(cmd):                               # STATE? doesn't answer within the wait…
        if cmd.strip() != "STATE?":
            orig(cmd)

    def q(cmd, **kw):                                  # …its answer arrives after the query gave up
        r = orig_q(cmd, **kw)
        if cmd == "STATE?":
            inst._pending.append("STATE=7")
        return r
    inst.write, d.query = slow_write, q
    qt = win.pages["laser"].query_test
    qt._fill(["L?", "STATE?", "F?"])
    qt.e_settle.setValue(0.0)
    qt.e_ready.setValue(0.3)
    qt.run(all_rows=True)
    pump(20, lambda: qt.b_run.isEnabled() and "queries sent" in qt.l_sum.text())
    rows = {qt.t.item(r, 0).text(): (qt.t.item(r, 1).text(), qt.t.item(r, 3).text()) for r in range(3)}
    assert rows["STATE?"] == ("[late] 7", "late"), rows                 # filed under its own query
    assert rows["F?"][1] == "answered" and "7" not in rows["F?"][0]       # F? got its own answer
    inst.write, d.query = orig, orig_q
    win.close()
    pump(0.3)



def test_laser_page_power_slider_and_fsc_test(world, tmp_path, monkeypatch):
    import time
    from PySide6.QtWidgets import QApplication, QMessageBox
    from laserlock import discovery
    from laserlock.gui.main_window import MainWindow
    from laserlock.settings import Settings
    app = QApplication.instance() or QApplication([])

    def pump(sec, until=lambda: False):
        t = time.time()
        while time.time() - t < sec and not until():
            app.processEvents()
            time.sleep(0.01)
    _use_sws(monkeypatch)
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    win = MainWindow(s, simulated=True)
    res = discovery.assign_roles(discovery.scan_all(), {})
    win.connect_found({"laser": res.assignments["laser"]}, res)
    pump(6, lambda: win.hub.has("laser"))
    pg = win.pages["laser"]
    pg.s_pw.setValue(-350)                                   # slider → boxes
    assert abs(pg.e_dbm.value() + 3.5) < 1e-9 and abs(pg.e_w.value() - 10 ** (-0.35) * 1e-3) < 1e-9
    pg._fsc_edited("dl", -0.4)                               # Δλ −0.4 pm → Δf ≈ +0.05 GHz at 1550 nm
    assert abs(pg.e_df.value() - 0.05) < 1e-9 and pg.s_fsc.value() == 5
    assert not pg.b_fsc.isEnabled()                          # locked until the test
    answers = iter([QMessageBox.Yes] * 4)
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: next(answers))
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    sent = []
    sws = world.models["laser_sws"]
    orig = sws.handle
    sws.handle = lambda c: (sent.append(c) if c.startswith("FSC") else None, orig(c))[1]
    pg.test_fsc()
    pump(10, lambda: s.get("ui.laser.fsc_confirmed"))
    assert sent == ["FSC=0.00", "FSC=0.05", "FSC=0.00"] and sws.fsc == 0.0
    assert s.get("ui.laser.fsc_confirmed") is True and pg.b_fsc.isEnabled()
    pump(2, lambda: win.hub.device("laser").fsc_confirmed)
    assert win.hub.device("laser").fsc_confirmed
    # a "No" answer: not confirmed, and Δf is put back to zero
    s.set("ui.laser.fsc_confirmed", False)
    sent.clear()
    answers2 = iter([QMessageBox.Yes, QMessageBox.Yes, QMessageBox.No])
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: next(answers2))
    pg.test_fsc()
    pump(10, lambda: sent[-1:] == ["FSC=0.00"] and len(sent) >= 3)
    pump(1)
    assert sent == ["FSC=0.00", "FSC=0.05", "FSC=0.00"] and s.get("ui.laser.fsc_confirmed") is False
    sws.handle = orig
    win.close()
    pump(0.3)


def test_laser_page_with_the_hp8168d(world, tmp_path):
    """HP 8168D in use: the SWS-only controls (FSC, query test, power limit) aren't shown."""
    import time
    from PySide6.QtWidgets import QApplication
    from laserlock import discovery
    from laserlock.gui.main_window import MainWindow
    from laserlock.settings import Settings
    app = QApplication.instance() or QApplication([])
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    win = MainWindow(s, simulated=True)
    win.show()
    res = discovery.assign_roles(discovery.scan_all(), {})
    assert res.assignments["laser"].kind == "hp8168"
    win.connect_found({"laser": res.assignments["laser"]}, res)
    t = time.time()
    while not win.hub.has("laser") and time.time() - t < 6:
        app.processEvents()
        time.sleep(0.02)
    pg = win.pages["laser"]
    tabs = [pg.tabs.tabText(i) for i in range(pg.tabs.count())]
    found = "hp8168e" if "8168E" in res.assignments["laser"].model.upper() else "hp8168d"
    assert tabs == ["All instrument options"] and pg.model_key == found   # follows the connected model
    assert not pg.b_fsc.isVisibleTo(pg) and not pg.pill_limit.isVisibleTo(pg)
    assert pg.s_pw.isVisibleTo(pg)                        # the power slider works for the HP too
    win.close()
