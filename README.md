# Tunable Laser Stabilization

Locks an **HP 8168D** tunable laser to a GPS-locked **Vescent FFC-100** comb tooth with a **SLICE-OPL #2** driving
a **Brimrose** AOM, and measures the beat on an **HP 8563E** spectrum analyzer. Three instruments: the OPL, the laser
and the analyzer. (Drivers for the JDSU SWS17101 laser and the Rigol MHO5104 oscilloscope stay in the code but are
out of the app — see `ENABLED_LASERS` in the add-on and `features.py`.)

Part of a three-application bench (CREOL, UCF): **Vescent FFC-100 GPS locking** (the comb) ·
**Tunable Laser Stabilization** (this) · **Lab Tools Management** (other instruments).

## Features

* Lock sequence: comb locked → laser on (asks to bring wavelength/power into range) → PLL limits → **beat near
  the target and steady** → servo → monitor (servo held, PLL output off the rails, beat FWHM/offset/movement).
* PLL polarity found automatically (beat above or below the tooth); "Monitor PLL output" relocks a railed servo.
* Beat monitor on the Laser lock and OPL #2 pages (HP 8563E), with the beat-note linewidth procedure (log scale,
  averaged −3 dB width, max-hold drift width).
* OPL #2 auto-tune for beat FWHM, movement or both, measured on the spectrum analyzer.
* Trends show the last hour with min / max insets (last hour and last 24 h / session); centred tables.
* Help → Manual (these docs) and Help → About (version and patch); app icon.
* Portable Windows program: `build_exe.bat` → "Tunable Laser Stabilization.exe" (no Python needed on the PC; GPIB
  still needs the PC's VISA driver).
* Shares instruments safely with Lab Tools Management (claims); command-line tool; full simulator.

## Quick start

```bat
python -m pip install -e .
laser-lock              (or: laser-lock --sim)
laser-lock-cli status
```

## Documentation

* [Installation](docs/installation.md) · [User guide](docs/user-guide.md) · [Configuration](docs/configuration.md)
* [Command-line tool](docs/cli.md) · [Python API guide](docs/api.md) · [API reference](docs/api-reference.md)
* [Instruments](docs/instruments.md) · [Architecture](docs/architecture.md) · [Troubleshooting](docs/troubleshooting.md)
* [Development](docs/development.md) · [Changelog](CHANGELOG.md)

## License

BSD 3-Clause — see [LICENSE](LICENSE) and [NOTICE](NOTICE.md).
