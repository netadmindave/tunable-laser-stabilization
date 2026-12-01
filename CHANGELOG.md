# Changelog

## 0.1.0 + patches 16–20
* 16: docs, `laser-lock-cli`, simulator fixes; obsolete Rigol window / frequency-monitor files retired.
* 17: SWS17101 power always in dBm (no unit query), FSC probe; HP 8168 kept in code; PLL-invert engage / relock;
  "Monitor PLL output" on OPL #2; OPL front-panel view.
* 18: SWS17101 query-test tab. 17–18 also: beat-note linewidth procedure (HP 8563E, log scale, averaged −3 dB width);
  LAN instruments and per-section scans in Devices; stale-reply drain for the SWS; power limit, FSC test.
* 19: HP 8168D back as the laser; SWS17101 out of the app (code kept).
* 20: the **oscilloscope is out of the app** (Rigol driver kept, `features.py`): the HP 8563E is the only beat
  instrument, auto-tune scores FWHM / movement on it; only the **HP 8168D** is offered; trends show the last hour with
  min / max insets and legends; centred tables; "updated … ago" on the beat spectrum; Help → Manual and About
  (version, patch, build); app icon; portable exe build (`build_exe.bat`, GitHub workflow) — scipy no longer needed;
  `.gitattributes` (CRLF for .bat); API reference generator (`tools/gen_api_reference.py`).

## 0.1.0 + patches 1–15
* Split from benchctl 0.4.0 as a stand-alone installation (patch 1: comb link, Rigol window).
* 2: scope and OPL share the Rigol safely; lock without the counter; scope FWHM monitor; auto-tune FWHM/movement.
* 3: auto-tune "FWHM and movement together". 4: Rigol device clear on connect; retry on startup.
* 5: Devices dialog — background VISA listing, no overlapping buttons. 6: rail detection → break and relock.
* 7: wavelength/power pulled from the laser; range check (1549.9–1550.2 nm, 200 µW–1 mW).
* 8–12: AUX laser settling (added, then removed: didn't work on the bench).
* 9: beat monitor on the Laser lock and OPL #2 pages (separate Rigol window removed).
* 13: shared instrument claims with Lab Tools Management.
* 14: HP 8563E as an alternative beat instrument.
* 15: beat check before the servo (near and steady), 70 MHz default span, linear display, editable values;
  the chosen 10 MHz reference is remembered and applied on connect.
* Command-line tool `laser-lock-cli` (roles, scan, info, options, get, set, do, poll, status, params, lock).
