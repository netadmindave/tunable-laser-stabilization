# Installation

Tunable Laser Stabilization is a Windows desktop application (PySide6 / Qt) written in Python. It also runs on Linux and macOS
for development and with the simulator, but the instrument drivers are tested on Windows.

## Requirements

* Windows 10 or 11
* Python 3.11 or newer (developed on 3.14) — Anaconda or a plain python.org install both work
* A VISA library for GPIB / USB-TMC instruments: Keysight IO Libraries Suite (IVI VISA) or NI-VISA
* GPIB interface for the tunable laser and the HP 8563E (if used)
* USB to SLICE-OPL #2; GPIB to the HP 8168D and the HP 8563E (with the PC's VISA driver: Keysight IO Libraries or
  NI-VISA)

The Python dependencies (numpy, PySide6, pyqtgraph, pyserial, pyvisa) are installed
automatically.

## Install

```bat
git clone https://github.com/netadmindave/tunable-laser-stabilization.git
cd tunable-laser-stabilization
python -m pip install -e .
```

`-e` (editable) means updates you pull or unzip into the folder take effect without reinstalling.
For the test suite: `python -m pip install -e .[test]`.

## Portable program (Windows 10 / 11, 64-bit)

The whole application with Python and every library inside — nothing to install on the PC that runs it except the
VISA driver GPIB needs (Keysight IO Libraries or NI-VISA, as for any GPIB software). Settings are shared with the
installed app.

* **One file:** `build_exe.bat` → `dist\Tunable Laser Stabilization.exe`. It unpacks itself on every start (a
  "Starting…" window shows meanwhile), so it opens a few seconds slower.
* **One folder:** `build_exe.bat folder` → `dist\Tunable Laser Stabilization\`; copy the whole folder. Starts almost
  instantly.
* `build_exe.bat` makes its own clean build environment (python.org Python, or a private Anaconda environment with
  pip wheels — never Anaconda's numpy, which adds Intel MKL). **Or let GitHub build it:** Actions → "Build portable
  exe" → Run workflow.
* If it can't start it says why in a message box and writes `LaserLock-error.log`. `--sim` runs it without
  hardware; `cli …` is the command-line tool.

## Launch

```bat
laser-lock                 the application
laser-lock --sim           against the built-in simulator (no hardware)
laser-lock-cli -h              the command-line tool (see docs/cli.md)
```

`python -m laserlock.gui.app` works too.

### Windows launcher (Anaconda)

`launch_apps.bat` (in the folder above the three application folders) activates your conda environment and
offers a menu for all three applications, without console windows. Set `CONDA_ENV` at the top of the file to the
environment you installed into. Its option **4** runs `pip install -e .` in each application folder; **D**
starts an application with a console window, to see why it won't start.

## Check the install

```bat
python -m pytest            (needs the [test] extra; everything runs against the simulator)
laser-lock --sim
```
