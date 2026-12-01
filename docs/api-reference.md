# API reference — `laserlock`

Generated from the source by `tools/gen_api_reference.py`: each public class, function and method with its signature and the first paragraph of its docstring. Built-in add-ons are listed under `laserlock_addons.<id>`, the name scripts import them by (after the add-on loader has run, e.g. via `laserlock.discovery.connect_all()` or `laserlock.addonkit.load_enabled()`).

## Modules

- [`laserlock._build`](#laserlock_build)
- [`laserlock.addonkit`](#laserlockaddonkit)
- [`laserlock.addonkit.api`](#laserlockaddonkitapi)
- [`laserlock.addonkit.installer`](#laserlockaddonkitinstaller)
- [`laserlock.addonkit.loader`](#laserlockaddonkitloader)
- [`laserlock.addonkit.manifest`](#laserlockaddonkitmanifest)
- [`laserlock.addonkit.registry`](#laserlockaddonkitregistry)
- [`laserlock.cli`](#laserlockcli)
- [`laserlock.core`](#laserlockcore)
- [`laserlock.core.base`](#laserlockcorebase)
- [`laserlock.core.claims`](#laserlockcoreclaims)
- [`laserlock.core.options`](#laserlockcoreoptions)
- [`laserlock.core.serialio`](#laserlockcoreserialio)
- [`laserlock.core.units`](#laserlockcoreunits)
- [`laserlock.core.visaio`](#laserlockcorevisaio)
- [`laserlock.datafile`](#laserlockdatafile)
- [`laserlock.discovery`](#laserlockdiscovery)
- [`laserlock.dsp`](#laserlockdsp)
- [`laserlock.gui`](#laserlockgui)
- [`laserlock.gui.app`](#laserlockguiapp)
- [`laserlock.gui.cards`](#laserlockguicards)
- [`laserlock.gui.connections`](#laserlockguiconnections)
- [`laserlock.gui.help`](#laserlockguihelp)
- [`laserlock.gui.log_window`](#laserlockguilog_window)
- [`laserlock.gui.main_window`](#laserlockguimain_window)
- [`laserlock.gui.options_panel`](#laserlockguioptions_panel)
- [`laserlock.gui.page_base`](#laserlockguipage_base)
- [`laserlock.gui.pages`](#laserlockguipages)
- [`laserlock.gui.pages.overview`](#laserlockguipagesoverview)
- [`laserlock.gui.plots`](#laserlockguiplots)
- [`laserlock.gui.reference_panel`](#laserlockguireference_panel)
- [`laserlock.gui.theme`](#laserlockguitheme)
- [`laserlock.gui.widgets`](#laserlockguiwidgets)
- [`laserlock.gui.windows`](#laserlockguiwindows)
- [`laserlock.gui.windows.base`](#laserlockguiwindowsbase)
- [`laserlock.gui.worker`](#laserlockguiworker)
- [`laserlock.settings`](#laserlocksettings)
- [`laserlock.sigproc`](#laserlocksigproc)
- [`laserlock_addons.laser_lock`](#laserlock_addonslaser_lock)
- [`laserlock_addons.laser_lock.autotune`](#laserlock_addonslaser_lockautotune)
- [`laserlock_addons.laser_lock.beat_check`](#laserlock_addonslaser_lockbeat_check)
- [`laserlock_addons.laser_lock.comb_link`](#laserlock_addonslaser_lockcomb_link)
- [`laserlock_addons.laser_lock.comb_tooth`](#laserlock_addonslaser_lockcomb_tooth)
- [`laserlock_addons.laser_lock.features`](#laserlock_addonslaser_lockfeatures)
- [`laserlock_addons.laser_lock.hp8168`](#laserlock_addonslaser_lockhp8168)
- [`laserlock_addons.laser_lock.hp8563e`](#laserlock_addonslaser_lockhp8563e)
- [`laserlock_addons.laser_lock.hp8563e_sim`](#laserlock_addonslaser_lockhp8563e_sim)
- [`laserlock_addons.laser_lock.laser_sequence`](#laserlock_addonslaser_locklaser_sequence)
- [`laserlock_addons.laser_lock.laser_setpoints`](#laserlock_addonslaser_locklaser_setpoints)
- [`laserlock_addons.laser_lock.opl_sim`](#laserlock_addonslaser_lockopl_sim)
- [`laserlock_addons.laser_lock.overview`](#laserlock_addonslaser_lockoverview)
- [`laserlock_addons.laser_lock.rail_relock`](#laserlock_addonslaser_lockrail_relock)
- [`laserlock_addons.laser_lock.rigol_mho5104`](#laserlock_addonslaser_lockrigol_mho5104)
- [`laserlock_addons.laser_lock.scope_owner`](#laserlock_addonslaser_lockscope_owner)
- [`laserlock_addons.laser_lock.sim`](#laserlock_addonslaser_locksim)
- [`laserlock_addons.laser_lock.sliceopl`](#laserlock_addonslaser_locksliceopl)
- [`laserlock_addons.laser_lock.sws17101`](#laserlock_addonslaser_locksws17101)

## `laserlock._build`

Which patch this code is at — and, inside a built exe, when and from what it was built.

### `info()`

version / patch; in a built exe also the build date and git commit (build.json, written by the build).

### `summary()`


## `laserlock.addonkit`

laserlock add-on system.


## `laserlock.addonkit.api`

The object every add-on's ``register(api)`` receives.

### class `AddonAPI(info, registry=…)`

- `add_chain_pill(self, key, caption, role, update, order=100)` — A status pill in the top lock-chain bar, updated from ``role``'s polls.
- `add_device(self, kind, cls, label='')` — An instrument driver class (subclass of laserlock.Device).
- `add_menu_action(self, menu, label, fn)` — An entry in the main menu bar; ``fn(main_window)``.
- `add_opener(self, kind, fn)` — How to open a found instrument. Serial instruments use ``serial_opener``; VISA ones need none.
- `add_overview_panel(self, key, cls, span='card', order=100)` — A panel on the Overview page. ``span`` is "card" (one grid cell) or "wide" (full row).
- `add_page(self, key, label, cls, role=None, section='', order=100)` — A page in the main window's navigation (``cls`` subclasses laserlock.gui.page_base.Page).
- `add_reference(self, role, input, mode='switch', status=None, option=None, detail=None, note='')` — Declare how ``role`` uses the 10 MHz (GPS) reference, for the Overview reference list.
- `add_role(self, role, label, kinds, capabilities=(), poll_s=1.0, bench_row=False, order=100)` — A job on the bench ("opl2", "scope", "sa"…). Calling it again for an existing role adds kinds, so a second add-on can plug a new instrument model into a role another add-on owns.
- `add_safe_standby(self, role, description)` — Safe standby / quit call ``safe_state()`` on this role (laser output off, emission off …).
- `add_scanner(self, name, label, scan)` — Anything that isn't serial or VISA (Ethernet discovery, a drive, …).
- `add_serial_probe(self, name, match, probe, exclusive=False, priority=50)` — Identify a USB-serial port. ``match(PortInfo)`` decides from VID/PID only (no bytes sent).
- `add_sim(self, fn)` — ``fn(world)`` adds this add-on's simulated instruments (``"sim:install"`` string is fine).
- `add_summary(self, role, fn)` — One-line live summary for the Overview "Bench instruments" table.
- `add_visa_classifier(self, fn)` — ``fn(idn_string) -> kind | None`` for instruments that answer *IDN?.
- `add_visa_probe(self, name, probe, priority=50)` — For GPIB instruments that do NOT answer *IDN? (``probe(inst, resource, bus, opts)``).
- `add_window(self, key, label, cls, role=None, order=100)` — A separate instrument window (``cls`` subclasses laserlock.gui.windows.base.InstrumentWindow).
- `on_connect(self, kind, fn)` — Called with (device, settings) right after the GUI opens an instrument of this kind.
- `resolve(self, spec)`
- `serial_opener(cls, baudrate=115200, timeout=1.0, **kw)` — Opener for drivers whose constructor takes ``(port, ser=...)``.


## `laserlock.addonkit.installer`

Requirement checks and pip installs for add-ons.

### `is_satisfied(req)`

True when the distribution is installed (and the version matches, when packaging is available).

### `missing(reqs)`

### `pip_command(reqs)`

### `pip_install(reqs, log=None, timeout=900)`

Install with the same Python that runs laserlock. Returns (ok, combined output).


## `laserlock.addonkit.loader`

Find add-on folders, check/install their requirements, import them and call ``register(api)``.

### `addon_dirs(settings=None)`

### `create_from_template(dest_dir, addon_id, name, cls_name='', role='', kind='')`

Copy the template add-on to ``dest_dir/addon_id`` with names filled in.

### `default_user_dir()`

### `ensure_loaded(settings=None, **kw)`

Load the enabled add-ons once per process (scripts get this through discovery). Without ``settings`` the user's settings file decides which add-ons are on, as in the GUI.

### `last_scan()`

### `load(addon_id, settings=None, auto_install=True, log=…)`

Load one add-on (and what it depends on) even if it is unchecked; return its package.

### `load_enabled(settings=None, auto_install=None, installer=None, log=None, include_all=False, only=None)`

Load every enabled add-on (dependencies first). ``include_all`` ignores the checkboxes.

### `load_one(info, settings=None, auto_install=True, installer=None, log=None)`

### `reset()`

Forget every loaded add-on (tests, or before a reload).

### `scan(settings=None)`

Read every manifest (no add-on code is imported). Returns {id: AddonInfo} in display order.

### `user_dirs(settings=None)`


## `laserlock.addonkit.manifest`

Add-on manifests (``addon.toml``) — read without importing any add-on code.

### class `AddonInfo(id, name, path, version='0.0.0', type='tool', category='Instruments', description='', author='', requires=…, depends=…, optional=…, laserlock='', entry='register', default_enabled=True, builtin=False, enabled=False, state='not loaded', error='', missing=…, overrides_builtin=False)`

Everything the manager shows about one add-on folder.

- `label`
- `module_name`

### `load_toml(path)`

### `read_manifest(folder, builtin=False)`


## `laserlock.addonkit.registry`

What the loaded add-ons contribute. The shell (discovery, GUI, simulator) reads only this.

### class `ChainSpec(key, caption, role, update, order=100, addon='')`


### class `DriverSpec(kind, cls, label, addon='', package='')`

- `get(self)`

### class `RefSpec(role, input, mode='switch', status=None, option=None, detail=None, note='', addon='')`

How one instrument uses the shared 10 MHz (GPS) reference — shown in the Overview list.


### class `Registry(addons=…, roles=…, drivers=…, serial_probes=…, visa_classifiers=…, visa_probes=…, scanners=…, openers=…, on_connect=…, pages=…, windows=…, overview=…, chain=…, safe_standby=…, summaries=…, sim_hooks=…, menu_actions=…, references=…)`

- `clear(self)`
- `driver(self, kind)`
- `role_label(self, role)`
- `roles_for_kind(self, kind)`
- `roles_with(self, capability)`

### class `RoleSpec(role, label, kinds, addon='', capabilities=(), poll_s=1.0, bench_row=False, order=100)`

- `poll_interval(self, settings)`

### class `Scanner(name, label, scan, addon='')`


### class `SerialProbe(name, match, probe, exclusive=False, priority=50, addon='')`


### class `UISpec(key, label, cls, role=None, section='', order=100, addon='', package='')`

- `get(self)`

### class `VisaSilentProbe(name, probe, priority=50, addon='')`


### `resolve(spec, package)`

'module:Name' relative to an add-on package -> object (or pass objects through).


## `laserlock.cli`

Tunable Laser Stabilization (Laser Lock) — command-line tool.

### class `Ctx(args)`

- `close(self)`
- `found_for(self, role)` — The saved instrument for ``role`` (no scan); in --sim mode, or if nothing is saved, a scan.
- `open(self, role)`
- `out(self, obj, text=None)`

### `build_parser(extra=None)`

### `cmd_do(ctx, a)`

### `cmd_get(ctx, a)`

### `cmd_info(ctx, a)`

### `cmd_lock(ctx, a)`

### `cmd_options(ctx, a)`

### `cmd_params(ctx, a)`

### `cmd_poll(ctx, a)`

### `cmd_roles(ctx, a)`

### `cmd_scan(ctx, a)`

### `cmd_set(ctx, a)`

### `cmd_status(ctx, a)`

### `main(argv=None)`

### `run(argv=None, extra_parsers=None, extra_commands=None)`


## `laserlock.core`


## `laserlock.core.base`

Common base for every instrument driver.

### class `Device()`

Base class. Subclasses set ``KIND`` and implement the hooks below.

- `close(self)`
- `diff(self, saved, keys=None, rel_tol=1e-09)` — Compare live settings against a saved snapshot -> {key: (live, saved)}.
- `find(cls, serial=None, **kw)` — Locate this instrument (by USB ID / *IDN? / serial) and open it.
- `identify(self)`
- `poll(self)` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `restore(self, snap, keys=None)` — Write back restorable settings from a snapshot.
- `safe_state(self)` — Put the instrument in a state that is safe to walk away from.
- `snapshot(self)`

### class `DeviceError(…)`

Instrument did not respond, rejected a command, or returned garbage.


### class `Identity(kind, model='', serial='', firmware='', raw='', extra=…)`

- `as_dict(self)`
- `key` — Stable key used to match a physical unit to a role.

### class `SafetyError(…)`

A request was refused because it would violate a hard safety rule.



## `laserlock.core.claims`

Cross-app instrument claims: an instrument connected in one app can't be connected in another.

### class `InUse(address, app)`


### `claim(address)`

Claim the instrument for this app. Returns None on success, or the name of the app holding it.

### `folder()`

### `holder(address)`

Name of another running app that holds this instrument, else None.

### `key(address)`

One key per physical instrument: USB VISA resources by vendor/product/serial (the '::0::' interface number and suffix are dropped), everything else by its normalised address.

### `release(address)`

### `release_all()`


## `laserlock.core.options`

Declarative instrument options.

### class `Opt(key, label, group='General', kind='number', get=None, set=None, choices=(), unit='', lo=None, hi=None, tip='', bools=('ON', 'OFF'), parse=None, scale=1.0, indexed=False)`

- `convert(self, raw)` — Instrument reply → Python value of this option's kind.
- `encode(self, value)` — Python value → text substituted for ``{v}`` in a SCPI ``set`` string.
- `pairs(self)`
- `readonly`

### class `OptionsMixin()`

Mixed into :class:`laserlock.core.base.Device`. Override ``options()`` for dynamic tables.

- `option(self, key)`
- `option_query(self, cmd)`
- `option_write(self, cmd)`
- `options(self)`
- `read_option(self, key)`
- `read_options(self, keys=None, group=None)`
- `write_option(self, key, value=None, readback=True)`

### `match_choice(raw, values)`

Map an instrument reply onto one of ``values`` (exact, numeric, or SCPI short/long form).


## `laserlock.core.serialio`

Serial helpers: an ASCII line transport and a port lister.

### class `PortInfo(device, description='', hwid='', vid=None, pid=None, serial_number='', manufacturer='')`

- `is_bluetooth`
- `usb_family` — Rough chip family from the USB vendor ID.

### class `SerialLine(port=None, baudrate=115200, timeout=1.0, eol='\r', quiet=0.05, ser=None)`

Thread-safe ASCII command/response transport.

- `close(self)`
- `is_open`
- `query(self, cmd, timeout=None)`
- `read(self, timeout=None)` — Wait for the reply to begin, then drain until the line goes quiet.
- `timeout`
- `write(self, cmd)`

### `list_serial_ports()`


## `laserlock.core.units`

Small unit helpers shared by drivers and the GUI.

### `ceil_125(val)`

Smallest 1-2-5 value ≥ val.

### `dbm_to_w(dbm)`

### `eng(value, unit='', digits=4)`

Engineering notation in powers of three: eng(2.5e7,'Hz') -> '25 MHz'.

### `first_125_below(val)`

Largest 1-2-5 step strictly below val.

### `nm_to_thz(nm)`

### `seq_125(lo, hi)`

Every 1-2-5 value from lo to hi inclusive (scope V/div and s/div steps).

### `snap_125(val)`

Nearest value on the 1-2-5 sequence.

### `snap_to_grid(value, step, origin=0.0)`

Nearest multiple of ``step`` (rounding up or down, whichever is closer).

### `thz_to_nm(thz)`

### `w_to_dbm(w)`


## `laserlock.core.visaio`

VISA helpers: a shared resource manager and a thread-safe instrument wrapper.

### class `VisaInstrument(resource=None, inst=None, timeout_ms=5000, read_termination='\n', write_termination='\n')`

Thin wrapper adding a lock, safe queries and timeout scoping.

- `clear(self)`
- `close(self)`
- `query(self, cmd, timeout_ms=None)`
- `query_binary_values(self, cmd, **kw)`
- `query_float(self, cmd, timeout_ms=None)`
- `read(self)`
- `read_raw(self)`
- `read_stb(self)`
- `set_timeout(self, ms)`
- `sleep(self, s)`
- `try_query(self, cmd, timeout_ms=None)` — Query that returns None on timeout instead of raising.
- `write(self, cmd)`

### `resource_manager(backend=None)`

One ResourceManager per process (opening several confuses NI-VISA).

### `set_resource_manager(rm)`

Inject a resource manager (used by the simulator).


## `laserlock.datafile`

Data files with the bench state in a header.

### class `CSVLog(path, kind='log', meta=None)`

Append-mode CSV (REC logs, scans): header written once when the file is created.

- `close(self)`
- `write(self, row)`

### `base_metadata(kind='')`

### `bench_metadata(bench)`

Metadata for scripts: every open device's snapshot (read-only) under ``instruments``.

### `current_metadata(kind='', extra=None)`

### `header_lines(meta)`

``# key: value`` lines; nested values are JSON on one line.

### `read_header(path)`

The ``# key: value`` header of a laserlock CSV back as a dict.

### `set_provider(fn)`

Register a function returning the current bench state (the GUI does this).

### `write_csv(path, header, columns=None, rows=None, kind='', meta=None, fmt='{:.10g}')`

Write a CSV with the metadata header. Give ``columns`` (one iterable per column) or ``rows``.


## `laserlock.discovery`

Find every instrument, identify it, and match it to its role by serial number.

### class `Bench(devices, scan, errors)`

Connected devices by role. ``bench.opl1``, ``bench.laser`` …

- `close(self)` — Safe state + close for every device.

### class `Found(kind, address, bus, model='', serial='', firmware='', how='', raw='', extra=…, role='', status='new', previous_address='')`

- `as_dict(self)`
- `label`

### class `Hooks()`

Indirection points so the simulator (or tests) can stand in for hardware.

- `get(self, name, default=None)`
- `reset(self)`
- `set(self, name, value)`

### class `ScanOptions(skip_bluetooth=True, serial=True, visa=True, serial_timeout=0.5, visa_timeout_ms=300, probe_exclusive_ports=False, exclude=(), scanners=…, extra_visa=())`


### class `ScanResult(found=…, skipped=…, unknown=…, duration_s=0.0, assignments=…, missing=…)`

- `by_kind(self, kind)`

### `assign_roles(result, saved_roles=None)`

Match found devices to roles: by (kind, serial) first, then by kind.

### `classify_idn(idn)`

### `connect_all(settings=None, opts=None, roles=None, remember=True, progress=None)`

Scan, match roles (by serial, from the settings file), open everything.

### `idn_query(port, eol, timeout, baudrate=115200, quiet=0.05)`

``*IDN?`` on a serial port with the given line ending ('' on no reply).

### `lan_addresses(settings)`

### `lan_resource(text)`

What you type → a VISA resource: "192.168.1.10" → TCPIP::192.168.1.10::INSTR; "192.168.1.20,gpib0,5" (LAN–GPIB gateway) → TCPIP::192.168.1.20::gpib0,5::INSTR; full resources as given.

### `open_found(f)`

Open a found instrument with its add-on's opener (VISA instruments need none). Claims it first: if another app has it connected, raises ``claims.InUse`` without touching it.

### `open_one(kind, serial=None, opts=None)`

Scan and open the first instrument of ``kind`` (optionally with ``serial``).

### `probe_visa_resource(rm, res, opts)`

### `remember_roles(result, settings)`

### `reopen(f)`

Open ``f`` again after it dropped off the bus (auto-reconnect).

### `scan_all(opts=None, progress=None, already_open=None)`

``already_open``: Found records of devices this session has open; they are listed without being probed again (an open COM port cannot be re-opened).

### `scan_serial(opts)`

### `scan_visa(opts)`

### `split_idn(idn)`

### `with_serial(port, baudrate, timeout, fn)`

Open ``port`` through the hook, run ``fn(ser)``, always close. Exceptions -> None.


## `laserlock.dsp`

Signal metrics shared by the beat check, auto-tune and frequency monitor.

### `amplitude_spectrum(v, dt, window='hann', unit='dBV', impedance=50.0)`

Single-sided amplitude spectrum of a real record.

### `carrier_to_pedestal_db(f, p_dbm, f0, exclude_hz, pedestal_hz)`

Carrier minus median pedestal level within ±pedestal_hz (higher is better).

### `integrated_phase_rms(v, dt, f0=None, band=(10.0, 1000000.0))`

RMS residual phase (rad) integrated over ``band`` (lower is better).

### `overlapping_adev(y_frac, tau0, ms=(1, 2, 4, 8, 16))`

Overlapping Allan deviation of fractional-frequency samples.

### `peak_frequency_fft(v, dt, fmin=0.0, fmax=None)`

Dominant frequency: Hann window + parabolic interpolation (from the notebook).

### `quicklook(v, dt, expected_hz, search_hz=1000000.0)`

Sub-bin frequency estimate. Returns (f_hz, sigma_f_hz, snr_db).

### `residual_phase(v, dt, f0=None, lp_hz=None)`

Demodulate at f0 and return the detrended, unwrapped phase (rad).

### `servo_bump_db(f, p_dbm, f0, inner_hz=10000.0, outer_hz=1000000.0)`

Highest point in the servo-bump annulus relative to the carrier (lower is better).


## `laserlock.gui`

PySide6 GUI. Launch with ``python -m laserlock.gui`` (add ``--sim`` for no hardware).


## `laserlock.gui.app`

Entry point: ``python -m laserlock.gui [--sim] [--settings PATH] [--no-scan]``.

### `install_wheel_guard(app)`

Number fields and dropdowns never change with the mouse wheel; the wheel scrolls the page instead.

### `main(argv=None)`


## `laserlock.gui.cards`

Reusable Overview building blocks for add-ons.

### class `OverviewPanel(hub, settings, main=None, title='', right=None)`

Base for anything placed on the Overview page by an add-on.

- `on_devices_changed(self)`
- `on_poll(self, role, d)`

### class `RoleCard(hub, settings, main=None)`

- `on_devices_changed(self)`
- `on_poll(self, role, d)`
- `transform(self, d)`


## `laserlock.gui.connections`

Startup dialog: scan, show what was found, assign roles (by serial), connect.

### class `ConnectionsDialog(parent, settings, simulated=False, already_open=None, identify_hook=None, failed=None, connected=None)`

- `chosen(self)` — role -> Found from the combo boxes (scanned, saved, already connected, or a port picked by hand).
- `connect_one(self, role)`
- `disconnect_one(self, role)`
- `identify(self, role)`
- `offline(self)`
- `options(self)`
- `reconnect_one(self, role)`
- `rescan(self, only=None)` — only = "serial" / "visa": scan that bus alone and keep the other section's results.
- `swap_opls(self)`


## `laserlock.gui.help`

Help → Manual (the docs, rendered) and Help → About (version, patch, build).

### class `AboutDialog(parent=None)`


### class `ManualDialog(parent=None)`


### `about_text()`

### `docs_dir()`

docs/ beside the source (installed app) or inside the exe.


## `laserlock.gui.log_window`

Logs window: everything the app logs, for troubleshooting.

### class `LogBuffer(maxlen=20000)`

Process-wide log store (thread-safe enough: deque appends are atomic; Qt signal is queued).

- `add(self, level, source, text)`
- `open_file(self, folder)`

### class `LogWindow(settings=None)`

- `copy(self)`
- `refill(self)`
- `save(self)`

### `attach_hub(hub)`

Event log and device states from the GUI hub.

### `install(log_folder='')`

Start capturing (call once, early).


## `laserlock.gui.main_window`

Main window shell: lock-chain bar, navigation, pages, status bar, instrument windows.

### class `ChainPill(caption)`

- `set(self, text, state)`

### class `MainWindow(settings, simulated=False)`

- `after_lock_sequence(self)` — Pages re-read their instruments after a sequence changed them.
- `assign_unit(self, role, kind, serial)` — Point ``role`` at the unit with ``serial`` (OPL / laser dropdowns).
- `change_data_folder(self)`
- `closeEvent(self, e)` — Close and leave every instrument exactly as it is (outputs, locks, servos). The next start reconnects to the saved devices without changing them.
- `connect_found(self, chosen, scan, remember=True, opened=None, only=False, on_done=None, after=None)` — Connect ``chosen`` roles. Opening instruments (and their on-connect hooks) runs in a background thread, so a slow or hung port never freezes the window. ``only=True`` leaves other roles alone.
- `connect_role(self, role, f, on_done=None, after=None)` — Connect one role now (the device finder's per-device Connect button). ``after``: an Event to wait for first (the previous connection closing), waited for in the background.
- `disconnect_role(self, role)` — Close one role without touching the instrument; returns an Event set when it's closed.
- `metadata(self)` — Bench state written into the header of every data file (laserlock.datafile).
- `open_data_folder(self)`
- `open_finder(self, failed=None)` — Device finder. It does not scan by itself: it shows the saved assignments and the free ports for each role; press Rescan to probe.
- `open_logs(self)`
- `open_window(self, key)`
- `page_specs`
- `restart(self)` — Close (instruments left exactly as they are) and start again.
- `safe_standby(self)`
- `show_about(self)`
- `show_manual(self)`
- `show_page(self, key)`
- `startup(self)` — Connect the devices saved last time, at their saved addresses — no scan. Anything that does not answer is listed in the device finder with the free ports it could be on.
- `switch_to_sim(self)`
- `toggle_rec(self, on)`
- `window_specs`

### `saved_found(role, s)`

A discovery.Found rebuilt from a saved role entry (no scan).


## `laserlock.gui.options_panel`

Setup tab built from a driver's ``OPTIONS`` table (see laserlock.core.options).

### class `OptionsPanel(hub, role, columns=2, intro='', groups=None, exclude_groups=None)`

- `read_all(self)`
- `read_one(self, key)`
- `refresh(self)`
- `showEvent(self, e)` — Options are read the first time the tab is actually shown, not when the window opens (some instruments flag an error for every setting they don't support).
- `write(self, key, value)`


## `laserlock.gui.page_base`

Base class for main-window pages.

### class `Page(hub, settings, main=None)`

A scrollable page bound to one or more roles. Subclasses build ``self.content``.

- `call(self, fn, on_done=None, log=None, role=None)`
- `connected`
- `header(self, title, sub='', pills=(), buttons=())`
- `on_devices_changed(self)`
- `on_poll(self, role, data)`
- `remember_state(self, role=None)` — Read the device snapshot and store it as 'last session' in the settings file.
- `restore_last_session(self, role=None)`
- `save_snapshot_csv(self, role=None)`


## `laserlock.gui.pages`


## `laserlock.gui.pages.overview`

Overview: panels contributed by the add-ons, the bench-instrument table and the event log.

### class `OverviewPage(hub, settings, main=None)`

- `on_devices_changed(self)`
- `on_poll(self, role, d)`


## `laserlock.gui.plots`

Plot widget used everywhere in the GUI.

### class `BenchPlot(height=170, ylabel='', xlabel='', title='')`

- `save_csv(self, path=None)`
- `save_png(self, path=None)`
- `set_labels(self, ylabel='', xlabel='')`
- `wheelEvent(self, ev)`

### class `BenchViewBox(parent=None, border=None, lockAspect=False, enableMouse=True, invertY=False, enableMenu=True, name=None, invertX=False, defaultPadding=0.02)`

Wheel and drag only act with Ctrl held; double-click re-enables auto-range.

- `mouseDoubleClickEvent(self, ev)`
- `mouseDragEvent(self, ev, axis=None)`
- `raiseContextMenu(self, ev)`
- `wheelEvent(self, ev, axis=None)`


## `laserlock.gui.reference_panel`

Overview panel: which instruments use the 10 MHz (GPS) reference, and whether it is on.

### class `ReferencePanel(hub, settings, main=None)`

- `apply_saved(self, role, opt)` — On connect: select the chosen reference the way unticking and re-ticking does (internal, then external), because some instruments report external after power-up but only lock once it is re-selected.
- `on_poll(self, role, d)`
- `rebuild(self)`
- `saved(self, role)` — The reference you chose for this role (True / False), or None if you never set it here.
- `set_ref(self, role, opt, on)`

### `reference_state(hub)`

{role: {input, mode, in_use}} for every declared reference user (used in data-file headers).


## `laserlock.gui.theme`

Dark instrument theme (matches the mockups).


## `laserlock.gui.widgets`

Small reusable widgets + helpers that persist field values to the settings file.

### class `DiffDialog(parent, title, intro, rows, ok_text='Write checked')`

Rows (key, live, saved [, note]) with a checkbox each. ``selected()`` → keys.

- `selected(self)`

### class `EngEdit(value=0.0, unit='')`

Number entry that accepts SI suffixes (20n, 1.5u, 2e-6) and shows engineering notation.

- `setValue(self, v)`
- `value(self)`

### class `Freshness(plot, pos=(52, 6))`

"updated 12 s ago" in the top-left corner of a plot that is refreshed on demand / on a timer.

- `ago(sec)`
- `mark(self)`

### class `History(window_s=3600.0, maxlen=20000)`

Trend data for the last ``window_s`` seconds (default 1 h), plus the min / max of each series since the session started (kept as two numbers, so they cost nothing however long the app runs).

- `add(self, **vals)`
- `day_label(self)`
- `extremes(self, key)` — (min, max) since the session started, or (None, None).
- `extremes_day(self, key)` — (min, max) over the last 24 h or the session, whichever is shorter.
- `extremes_hour(self, key)` — (min, max) over the data shown (the last hour).
- `series(self, key)` — (minutes before now, values) for the window — NaNs (other series' samples) removed.

### class `Inset(plot, fmt='{:.4g}', unit='')`

Small read-out in the top-left corner of a plot: min / max since the session started.

- `show_extremes(self, lo, hi)`
- `show_from(self, hist, key, extra='')` — Two lines: min / max over the last hour, and over the last 24 h or the session (shorter).

### class `LogView(max_lines=2000)`

- `add(self, tag, msg)`

### class `NumEdit(value=0.0, unit='')`

Plain number entry (no SI prefix on display) for dB, ratios, counts … Shows up to 7 significant digits.

- `setValue(self, v)`

### class `Panel(title='', right=None)`

Rounded card with a title row; add widgets to ``.body``.

- `add(self, w)`
- `add_right(self, w)`
- `set_title(self, text)`

### class `Pill(text='', state='idle')`

- `set(self, text, state='idle')`

### class `Readout(caption, value='—', big=False, unit='')`

Caption over a monospaced value.

- `set(self, value, fmt='{}', color=None)` — ``fmt`` is a format string, or ``"si:<unit>[:<scale>[:<digits>]]"`` for SI notation (value × scale shown with a prefix, e.g. "si:Hz:1e6" for a value given in MHz).
- `set_si(self, value, unit=None, digits=6, color=None)` — Value in SI notation with a prefix (12.5 MHz, 340 µW, 2.1 ns).

### class `Seg(options, current=0)`

Segmented button group. ``changed`` emits the selected index.

- `index(self)`
- `set_index(self, i, emit=False)`

### class `StepRow(num, title)`

- `set(self, status, detail='')`

### `bind(settings, key, w, default=None)`

Load the saved value into ``w`` and save every change (autosaved settings file).

### `button(text, kind='', slot=None, tip='')`

### `combo(items, current=None)`

### `confirm(parent, title, text, ok_text='Continue', danger=False)`

Yes/no question. Returns True straight away when confirmations are switched off.

### `confirm_checks(parent, title, text, checks, ok_text='Turn on')`

Confirmation that needs every checkbox ticked. Skipped when confirmations are off.

### `dspin(value=0.0, lo=-1000000000000.0, hi=1000000000000.0, decimals=4, step=0.1, suffix='')`

### `field(caption, widget)`

### `fit_time(plot)`

x-axis = the data actually held: grows from the start of the session up to the plot's maximum (1 h).

### `fmt_num(v, f='{:.4f}')`

### `grid(items, cols=3, spacing=10)`

### `hbox(*items, stretch_end=False, spacing=8)`

### `ispin(value=0, lo=0, hi=1000000000, suffix='')`

### `label(text='', kind='lbl', wrap=False)`

### `legend(plot, corner='top-right')`

A legend in a corner of a plot; curves added afterwards with name="…" appear in it.

### `mark_changed(w, changed)`

### `notice(parent, title, text)`

Information the user asked for (always shown).

### `pen(color, width=1.5, dash=False)`

### `plot(height=170, ylabel='', xlabel='', title='')`

Bench plot: auto-range, Ctrl+wheel zoom, SI-prefixed axes for SI units, right-click export.

### `refresh_every(settings, key, default_s=5, on=True)`

"Auto-refresh every [5 s ▾]": a checkbox and an interval list, both remembered. Returns (container, checkbox, combo); combo.currentData() is the interval in seconds.

### `scroll(widget)`

### `set_combo_data(c, value)`

### `set_row(t, r, values, colors=None)`

### `table(headers, rows=0, stretch_last=True)`

### `time_plot(plot, minutes=60.0, y_range=None)`

A trend plot of the last ``minutes`` at most: the x-axis follows the data (fit_time) and stops growing at ``minutes``. Optionally a fixed y range.

### `vbox(*items, spacing=10, margins=(0, 0, 0, 0))`

### `vbox_widget(*items, spacing=6)`

Widgets stacked in a container widget (e.g. a caption above a plot).


## `laserlock.gui.windows`


## `laserlock.gui.windows.base`

Base for separate instrument windows (scopes, analyzers, generators, meter, SuperK).

### class `InstrumentWindow(hub, settings, main=None)`

- `add_tabs(self, main, setup_intro='', extra=())` — Main controls in a "Control" tab and every driver option in a "Setup" tab.
- `call(self, fn, on_done=None, log=None)`
- `closeEvent(self, e)`
- `connected`
- `data_path(self, stem, ext='csv')`
- `make_body(self, margins=(16, 14, 16, 16))`
- `make_toolbar(self, items=())` — Top bar: buttons (text, kind, slot) or widgets, then a connection pill + address.
- `on_devices_changed(self)`
- `on_poll(self, d)`
- `save_columns(self, stem, header, columns, ask=True, meta=None)` — CSV with the bench-state header (see laserlock.datafile).
- `showEvent(self, e)`


## `laserlock.gui.worker`

One worker thread per device: a job queue plus a ~1 Hz poll.

### class `DeviceWorker(role, device, poll_s=1.0, reopen=None, on_reopen=None)`

- `call(self, fn, on_done=None, on_error=None)`
- `stop(self, safe=True, timeout=5.0, wait=True)` — Close the device in its own thread. Pending jobs are dropped first, so a backlog (or one slow call) doesn't hold up closing. ``wait=False`` returns at once with an Event set when it's closed.

### class `Hub(settings)`

All workers, the event log and the poll logger.

- `attach(self, role, device, found=None, poll_s=1.0, reopen=None, on_reopen=None)`
- `call(self, role, fn, on_done=None, on_error=None, log=None)`
- `close_all(self, safe=True, timeout=2.0)` — Close every instrument in parallel and wait at most ``timeout`` seconds in total (worker threads are daemons, so one stuck on a slow port can't stop the app from exiting).
- `detach(self, role, safe=True, wait=True)` — Stop the role's worker. With ``wait=False`` the window never blocks: the returned Event is set once the instrument is closed.
- `device(self, role)`
- `emit_log(self, tag, msg)`
- `has(self, role)`
- `last(self, role)`
- `start_logging(self, folder)`
- `stop_logging(self)`


## `laserlock.settings`

Auto-saved settings file.

### class `Settings(path=None, autosave_delay=1.0, autosave=True)`

Dotted-key settings store with debounced atomic autosave.

- `delete(self, key)`
- `device_state(self, role)`
- `flush(self)` — Save if anything changed since the last write.
- `get(self, key, default=None)`
- `load(self)`
- `on_change(self, cb)`
- `role(self, role)`
- `save(self)` — Write now (atomic). Returns the path written.
- `save_device_state(self, role, snapshot)`
- `set(self, key, value)`
- `set_role(self, role, kind, serial, model='', address='')`
- `update(self, key, values)`

### `default_data_dir()`

Where recordings, scans and captures go unless the user picks a folder.

### `default_settings_path()`


## `laserlock.sigproc`

Signal processing without scipy (keeps the portable exe ~70 MB smaller).

### `brentq(f, a, b, xtol=2e-12, maxiter=200)`

Root of f in [a, b] (f(a), f(b) of opposite sign) to within xtol — bisection.

### `decimate(x, q)`

scipy.signal.decimate(x, q, zero_phase=False): 8th-order Chebyshev I low-pass as second-order sections (as scipy does), then every q-th sample.

### `detrend(x)`

scipy.signal.detrend(x) — remove the least-squares straight line.

### `fir_filter(b, x)`

scipy.signal.lfilter(b, 1, x) for 1-D x.

### `iir_filter(b, a, x)`

scipy.signal.lfilter(b, a, x) (direct form II transposed, zero initial state).

### `sos_filter(sos, x)`

scipy.signal.sosfilt(sos, x): cascaded second-order sections (direct form II transposed).

### `welch(x, fs=1.0, window='hann', nperseg=256)`

scipy.signal.welch: one-sided PSD (density), 50 % overlap, each segment's mean removed.


## `laserlock_addons.laser_lock`

Laser lock module — HP 8168D laser, SLICE-OPL #2 (Brimrose AOM), HP 8563E (beat instrument), Laser lock page.

### `register(api)`


## `laserlock_addons.laser_lock.autotune`

Auto-tune an OPL servo filter.

### class `AutoTuner(opl, cfg, scope=None, sa=None, on_trial=None, on_log=None)`

- `apply_best(self)`
- `estimate_trials(self)`
- `locked(self)`
- `measure(self)` — Score for the chosen metric; scope metrics also fill ``self.last_extra``.
- `measure_scope(self)` — ≥ 3 captures: integrated phase (rad), median FWHM (Hz), movement = std of the peak (Hz).
- `revert(self)`
- `run(self)`
- `start_thread(self)`
- `stop(self)`

### class `Trial(gain_db, int_hz, diff_hz, clamp, score, locked, extra=…)`

- `as_dict(self)`

### class `TuneConfig(metric='fwhm_scope', gains_db=…, int_corners_hz=…, diff_corners_hz=None, gain_clamp=None, strategy='coordinate', dwell_s=5.0, averages=4, max_trials=60, max_gain_step_db=2.0, revert_on_loss=True, scope_channel=2, scope_span_hz=2000000.0, band_hz=(10.0, 1000000.0))`

- `as_dict(self)`
- `from_dict(cls, d)`


## `laserlock_addons.laser_lock.beat_check`

When an OPL counter shows no beat, look for it with the spectrum analyzer or scope.

### class `BeatCheckConfig(source='scope', center_hz=None, span_hz=20000000.0, rbw_hz=100000.0, min_dbm=-60.0, scope_channel=2, every_s=10.0, offer_retarget=False)`

- `as_dict(self)`
- `from_dict(cls, d)`

### class `BeatResult(found, source='', freq_hz=nan, level_dbm=nan, target_hz=nan, note='', trace_f=None, trace_p=None)`

- `offset_hz`

### `beat_fwhm(t, v, center_hz, span_hz=2000000.0, trace=False)`

FWHM of the beat in a scope record (Hann FFT, half power = −3 dB, linear interpolation).

### `check_with_sa(sa, center_hz, cfg, name='spectrum analyzer')`

### `check_with_scope(scope, center_hz, cfg, name='scope FFT')`

### `measure_beat(scope, channel, center_hz, span_hz=2000000.0, trace=False)`

One scope capture → beat FWHM / peak (the scope only watches; nothing is changed).

### `measure_beat_any(dev, center_hz, span_hz, channel=2, trace=False)`

Scope (time record → FFT) or spectrum analyzer: same result fields either way.

### `measure_beat_sa(sa, center_hz, span_hz=2000000.0, trace=False)`

One analyzer sweep around the target → beat FWHM / peak. Centre and span are set only when they differ (nothing else on the analyzer is changed); the RBW is the analyzer's own (coupled unless you set it).

### `measure_linewidth_sa(sa, center_hz, span_hz=20000000.0, rbw_hz=300000.0, vbw_hz=300000.0, sweep_s=0.05, n=20, find_span_hz=70000000.0, wl_nm=1550.0, progress=None, stop=None)`

Beat-note linewidth with the HP 8563E, following the bench procedure (Beat_Note_Linewidth_1550nm): find the beat in a wide span, zoom to ``span_hz`` around it (RBW / VBW 300 kHz, 50 ms sweep, LOG scale, reference level just above the peak so the top isn't clipped), average ``n`` sweeps — as true power, on the PC — and read the −3 dB width. A max-hold trace is kept alongside: its width shows how much is slow drift.

### `spectrum_fwhm(f, p_dbm, center_hz, span_hz, rbw_hz=None, trace=False)`

Beat peak and −3 dB width from an analyzer trace (dBm). The width can't be narrower than the RBW: a FWHM ≈ rbw_hz means the line is narrower than the analyzer resolves.

### `to_dbm(p, unit)`

Analyzer trace in its amplitude unit → dBm (50 Ω). On a LIN screen the 8563E returns volts (RL shown in mV) or watts; the FWHM must be taken on power, in dB.

### `verify_beat(opl, sa=None, scope=None, cfg=None, sa_name='spectrum analyzer', scope_name='scope FFT')`

Counter first; if it shows nothing, ask the analyzer (or scope).


## `laserlock_addons.laser_lock.comb_link`

Comb state from the Vescent Comb application.

### `comb_locked(settings=None, require=True)`

For the laser lock sequence: (ok, note). ``require=False`` lets a missing comb app pass.

### `default_path()`

### `fceo_hz(settings=None)`

### `read_status(settings=None)`

The last comb status, plus ``age_s`` and ``ok_file``. ``{}``-like dict when missing.

### `status_path(settings=None)`

### `verdict(st)`

(text, kind) for a pill: ok / warn / bad / idle.


## `laserlock_addons.laser_lock.comb_tooth`

Which comb tooth is the laser next to?  ν_n = n·f_rep + f_ceo.

### class `Tooth(n, nu_n_hz, lambda_n_nm, offset_hz, expected_beat_hz, n_uncertainty, side, measured_beat_hz=None, laser_hz_if_above=None, laser_hz_if_below=None)`


### `laser_sigma_hz(nu_hz, accuracy_nm)`

Frequency uncertainty of a wavelength readback with ±``accuracy_nm`` absolute accuracy.

### `nearest_tooth(nu_hz, frep_hz, fceo_hz=0.0, sigma_nu_hz=None, measured_beat_hz=None)`


## `laserlock_addons.laser_lock.features`

What this bench uses. The oscilloscope (Rigol MHO5104) is out of the app: the beat is measured on the HP 8563E spectrum analyzer only. Its driver stays in the code (rigol_mho5104.py); set SCOPE_ENABLED = True to bring it back.


## `laserlock_addons.laser_lock.hp8168`

HP / Agilent 8168D and 8168E tunable laser sources (GPIB, SCPI-like).

### class `HP8168(resource=None, model=None, inst=None, timeout_ms=15000)`

- `check_errors(self)`
- `clear(self)`
- `close(self)`
- `get_am_frequency(self)`
- `get_am_source(self)`
- `get_am_state(self)`
- `get_power_w(self)`
- `get_wavelength_nm(self)`
- `identify(self)`
- `output_is_on(self)`
- `output_off(self)`
- `output_on(self, confirm=True)` — Laser current on. (``confirm`` is accepted for older scripts and ignored.)
- `poll(self)` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `reset(self)`
- `safe_state(self)` — Put the instrument in a state that is safe to walk away from.
- `self_test(self)`
- `set_am_frequency(self, hz)`
- `set_am_source(self, code)`
- `set_am_state(self, on)`
- `set_coherence_control(self, on)`
- `set_frequency_thz(self, thz)`
- `set_power_dbm(self, dbm)`
- `set_power_uw(self, uw)`
- `set_power_w(self, watts)`
- `set_wavelength(self, wl_nm)`
- `set_wavelength_nm(self, wl_nm)`
- `snap(self, wl_nm)`
- `snapshot(self)`
- `status(self)`
- `step(self, n_steps=1)`
- `stepped_sweep(self, start_nm, stop_nm, step_nm, dwell_s=0.5, callback=None, stop_event=None, confirm=True)` — Software step + dwell. Output on at start, always off at the end.


## `laserlock_addons.laser_lock.hp8563e`

HP / Agilent 8563E spectrum analyzer (GPIB, HP proprietary commands).

### class `HP8563E(resource=None, inst=None, timeout_ms=30000, sweep_timeout_s=120)`

- `amplitude_unit(self)`
- `clear(self)`
- `close(self)`
- `configure(self, center_hz=None, span_hz=None, ref_dbm=None, rbw_hz=None, vbw_hz=None, atten_db=None, sweep_time_s=None)`
- `continuous(self)`
- `ext_ref(self)`
- `fetch_trace(self, trace='TRA')`
- `get_scale(self)`
- `identify(self)`
- `marker_at(self, f_hz)`
- `markers_off(self)`
- `next_peak(self)`
- `peak_search(self)`
- `poll(self)` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `qf(self, cmd)`
- `reset(self)`
- `set_averaging(self, count=10, enable=True)`
- `set_center_hz(self, f)`
- `set_detector(self, mode='POS')`
- `set_ext_ref(self, on)`
- `set_rbw_hz(self, f)`
- `set_ref_dbm(self, d)`
- `set_scale(self, scale='log', db_per_div=10)` — 'log' → LG n dB/div with dBm; 'lin' → LN with watts (traces then come back in W).
- `set_span_hz(self, f)`
- `set_start_stop(self, a, b)`
- `set_trace_mode(self, mode='CLRW', trace='TRA')`
- `set_vbw_hz(self, f)`
- `settings(self)`
- `single_sweep(self)`
- `snapshot(self)`
- `stitched_sweep(self, start_hz, stop_hz, resolution_hz=None, total_points=None, rbw_hz=None, vbw_hz=None, stop_event=None, progress=None)`
- `sweep_and_fetch(self, trace='TRA')`
- `w(self, cmd)`
- `write_option(self, key, value=None, readback=True)`


## `laserlock_addons.laser_lock.hp8563e_sim`

Simulated HP 8563E for Laser Lock: shows the laser↔comb beat (narrow when OPL #2 is locked).

### class `HP8563EModel(world)`

- `handle(self, c)`

### `install(world)`


## `laserlock_addons.laser_lock.laser_sequence`

Laser lock sequence: put the tunable laser on the comb with SLICE-OPL #2 (Brimrose AOM).

### class `Aborted(…)`


### class `LaserLockParams(wavelength_nm=None, power_uw=None, require_comb=True, pll_min_v=7.0, pll_max_v=12.0, enforce_limits=True, rail_margin=0.05, rail_relocks=2, rail_s=2.0, linewidth_n=20, invert_wait_s=2.0, off_wait_s=5.0, break_wait_s=0.5, setpoint_check=True, window_hz=200.0, dwell_s=5.0, poll_s=0.5, servo_wait_s=2.0, scope_channel=2, beat_role='sa', scope_span_hz=70000000.0, beat_near_hz=10000000.0, beat_still_hz=10000000.0, beat_still_s=30.0, beat_timeout_s=600.0, beat_every_s=1.0, scope_every_s=1.0, max_fwhm_hz=0.0, dry_run=False)`

- `as_dict(self)`
- `from_dict(cls, d)`

### class `LaserLockSequence(devices, params=None, on_step=None, on_log=None, on_sample=None, ask=None, comb_status=None)`

``devices``: laser, opl2 (required), scope (optional: monitor only). ``comb_status() -> (ok, note)`` reports the comb lock (default: the Vescent Comb app's status file).

- `pause(self, on=True)`
- `pll_railed(self, out, lo, hi)` — True if the PLL output sits within ``rail_margin`` of PLLMIN/PLLMAX (None if unreadable).
- `run(self)`
- `start(self)`
- `stop(self)`

### class `StepState(id, title, status='wait', detail='')`



## `laserlock_addons.laser_lock.laser_setpoints`

Laser wavelength / power working range for the comb lock, and "fields follow the laser".

### class `FieldPull(*widgets)`

Decides when the entry fields may be refreshed from the laser.

- `clear(self)` — After Set: follow the laser again straight away.
- `free(self)`

### `apply(laser, changes)`

### `check(wl_nm, power_w)`

{"wavelength_nm": (now, proposed), "power_w": (now, proposed)} for whatever is out of range.

### `describe(changes)`


## `laserlock_addons.laser_lock.opl_sim`

Simulated SLICE-OPL (OPL #2).

### class `OPLModel(world, serial, target_mhz, has_beat=True, pll=(0.0, 10.0, 5.0))`

- `handle(self, cmd)`
- `servo_quality(self)` — Lock lost above about -43 dB gain (used by the auto-tune simulation).
- `true_beat_hz(self)`
- `update_lock(self)` — Like the bench: once the servo is on without a lock the integrator rails, and it stays railed (won't capture even if the beat comes within range) until the servo is switched off.


## `laserlock_addons.laser_lock.overview`

Laser-lock cards for the Overview page.

### class `LaserCard(hub, settings, main=None)`

- `transform(self, d)`

### class `OPL2Card(hub, settings, main=None)`

- `transform(self, d)`


## `laserlock_addons.laser_lock.rail_relock`

Engage and relock the OPL #2 servo when the beat may be above *or* below the comb tooth.

### `engage(opl, log=…, rail_s=2.0, invert_wait_s=2.0, sleep=…, check=…, poll_s=0.2)`

Servo ON; invert the PLL once if it rails for more than ``rail_s``. True = holding off the rails.

### `rail_state(out, lo, hi, margin=0.02)`

"low" / "high" when the PLL output sits on a rail, "" when off the rails, None if unreadable.

### `railed_for(opl, seconds, sleep=…, poll_s=0.2, check=…)`

True if the PLL output is on a rail for the whole of ``seconds`` (any sample off the rails → False).

### `read_rail(opl)`

### `relock(opl, log=…, off_wait_s=5.0, rail_s=2.0, invert_wait_s=2.0, sleep=…, check=…, poll_s=0.2)`

Servo OFF, wait ``off_wait_s``, then engage (with the invert step).


## `laserlock_addons.laser_lock.rigol_mho5104`

Rigol MHO5104 oscilloscope (USB-TMC, SCPI).

### class `RigolMHO5104(resource=None, inst=None, timeout_ms=5000)`

- `arm_and_wait(self, timeout_s=20)` — :SINGle, then require the status to LEAVE stop before waiting for it.
- `autorange_displayed(self, fill_divisions=6.0)` — Auto V/div on every displayed channel; returns {channel: V/div}.
- `autorange_vertical(self, channel=1, fill_divisions=6.0, passes=4, coarse=True)` — Adjust V/div so Vpp fills ~6 of 8 divisions (from the monitor notebook).
- `autoscale(self)` — MHO5000: :AUToset (:AUToscale is not defined on this series).
- `capture(self, channel=1, max_points=None)` — Generic "scope" capability: CH<n> -> (t_s, v_V); leaves the scope running. At most ``max_points`` (1 M by default) so a deep memory setting can't stall the link.
- `capture_channels(self, channels, points=None, fmt='WORD')` — Capture several channels from ONE stopped acquisition (shared time axis).
- `capture_waveform(self, channel=1, points=None, fmt='WORD', chunk_points=1000000, resume=False)` — Read CH<n> from deep memory. Returns (t_s, v_V, preamble).
- `channel_display(self, n, on)`
- `check_errors(self)`
- `clear_display(self)`
- `close(self)`
- `cursor_item(self)`
- `cursor_mode(self, mode='MAN')`
- `ext_ref(self)`
- `force_trigger(self)`
- `get_acquire(self)`
- `get_all_channels(self)`
- `get_awg(self)`
- `get_channel(self, n)`
- `get_math(self, math_n)`
- `get_timebase(self)`
- `get_trigger(self)`
- `identify(self)`
- `math_display(self, math_n, on)`
- `measure(self, item, channel=1)`
- `measure_all(self, channel=1, items=None)`
- `option_query(self, cmd)`
- `option_write(self, cmd)`
- `plan_nyquist(freq_hz, mdepth=100000)` — Same arithmetic as scope_setup_for_nyquist() in the notebook.
- `poll(self)` — Kept to one query: anything more is read when a window asks for it.
- `q(self, cmd, timeout_ms=None)`
- `qf(self, cmd, timeout_ms=None)`
- `read_preamble(self)`
- `recover(self)`
- `reset(self)`
- `run(self)`
- `save_waveform(self, path, channels=(1,), points=None, fmt='WORD')`
- `screen_capture(self, channels)` — What the screen shows right now (:WAVeform:MODE NORMal, BYTE): small, quick, and the scope keeps running. Returns {channel: (t_s, v_V)}.
- `screenshot(self, path)`
- `screenshot_bytes(self)` — Returns PNG bytes (BMP if Pillow is missing).
- `set_acquire(self, acq_type='NORM', averages=4, mdepth=None)`
- `set_acquire_type(self, t)`
- `set_awg_frequency(self, hz)`
- `set_awg_function(self, func='SIN')`
- `set_channel(self, n, scale_v=None, offset_v=None, coupling=None, bwlimit=None, probe=None, impedance=None, unit=None, invert=None, display=None)`
- `set_ext_ref(self, on)` — Rear 10 MHz REF IN on/off (Utility → EXT 10M IN).
- `set_math(self, math_n=1, operator='ADD', source1='CHAN1', source2='CHAN2', scale=1.0, offset=0.0, display=True, fft_center_hz=None, fft_window='HANN', fft_unit='DB')`
- `set_math_fft_center(self, math_n, center_hz)`
- `set_math_fft_span(self, span_hz, mdepth=None)` — FFT span = MDEPth / (timebase × 20); sets the timebase to get it.
- `set_memory_depth(self, n)`
- `set_ref_clock(self, mode)` — CINP (use the external 10 MHz), COUT (output the internal one) or OFF.
- `set_timebase(self, scale_s, offset_s=0.0, mode='MAIN')`
- `set_timebase_offset(self, off_s)`
- `set_timebase_scale(self, scale_s)`
- `set_trigger_edge(self, source='CHAN1', slope='POS', level_v=0.0, sweep='AUTO', coupling='DC', holdoff_s=8e-09)`
- `set_trigger_pulse(self, source='CHAN1', when='GRE', width_s=1e-06, level_v=0.0, sweep='AUTO')`
- `setup_for_nyquist(self, freq_hz, channel=1, mdepth=100000, coupling='DC', probe=1, trigger_level_v=0.0, trigger_slope='POS')`
- `single(self)`
- `snapshot(self)`
- `status(self)`
- `stop(self)`
- `trigger_status(self)`
- `w(self, cmd, quiet=False)`
- `wait_trigger(self, timeout_s=10)`

### `build_options()`


## `laserlock_addons.laser_lock.scope_owner`

Who may use the Rigol right now: the Rigol window, or one OPL #2 / Laser lock feature — never both.

### `acquire(name, wait_s=0.0)`

Take the scope for a feature. False while the Rigol window is open (or another feature holds it longer than ``wait_s``). The same name may acquire again (counted).

### `blocked_reason(name='')`

'' when ``name`` could take the scope now, otherwise why not.

### `owner()`

### `release(name)`

### `reset()`

Tests only.

### `set_window_open(on)`

### `subscribe(cb)`

### `unsubscribe(cb)`

### `window_has_scope()`

The Rigol window is open and no feature is still holding the scope.

### `window_open()`


## `laserlock_addons.laser_lock.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

### class `HP8168Model(model='HP8168D', serial='3610G00108')`

- `handle(self, c)`

### class `RigolModel(world)`

- `binary(self, cmd)`
- `handle(self, c)`
- `srate(self)`

### class `SWSModel()`

- `handle(self, c)`

### `install(world)`

OPL #2 on COM11, HP 8168E + SWS17101 on GPIB, Rigol on USB.


## `laserlock_addons.laser_lock.sliceopl`

Vescent SLICE-OPL offset phase lock (USB serial, CR, ASCII).

### class `SliceOPL(port=None, baudrate=115200, timeout=1.0, ser=None)`

- `beat_error_hz(self, counter_offset_mhz=0.0)` — (target - offset - measured) in Hz. Positive = beat is LOW.
- `close(self)`
- `command(self, cmd)`
- `dds_auto(self)`
- `disable_cp(self)`
- `flash_identify(self, cycles=3, period_s=0.4)` — Blink the front-panel backlight so you can see which box this is.
- `get_aux_bias(self)`
- `get_aux_enabled(self)`
- `get_aux_gain(self)`
- `get_aux_invert(self)`
- `get_aux_max(self)`
- `get_aux_min(self)`
- `get_aux_target(self)`
- `get_backlight(self)`
- `get_bn_max(self)`
- `get_dds_freq(self)`
- `get_dds_internal(self)`
- `get_dds_raw(self)`
- `get_dds_ref_freq(self)`
- `get_diff_corner(self)`
- `get_ext_ref_bw(self)`
- `get_front_in_a(self)`
- `get_front_in_b(self)`
- `get_front_out1(self)`
- `get_front_out2(self)`
- `get_front_out2_mux(self)`
- `get_gain_clamp(self)`
- `get_integrator_corner(self)`
- `get_integrator_hold(self)`
- `get_lock_range(self)`
- `get_m1(self)`
- `get_m2(self)`
- `get_n1(self)`
- `get_n2(self)`
- `get_pfd_uses_dds(self)`
- `get_pll_bias(self)`
- `get_pll_gain(self)`
- `get_pll_invert(self)`
- `get_pll_max(self)`
- `get_pll_min(self)`
- `get_ramp(self)`
- `get_ramp_adc_gain(self)`
- `get_ramp_channel(self)`
- `get_ramp_freq(self)`
- `get_ramp_points(self)`
- `get_ramp_range(self)`
- `get_rear_mux(self)`
- `get_servo(self)`
- `get_target_beatnote(self)`
- `get_trigger_in(self)`
- `get_trigger_out(self)`
- `get_volume(self)`
- `has_beat(self, min_mhz=1.0)`
- `identify(self)`
- `idn(self)`
- `integrator_hold(self, on)`
- `poll(self)` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `query(self, cmd)`
- `query_float(self, cmd)`
- `query_int(self, cmd)`
- `query_value(self, cmd)`
- `read_all_voltages(self)`
- `read_beatnote(self)`
- `read_reference(self)`
- `read_voltage(self, channel)`
- `reset(self)`
- `safe_state(self)` — Servo state is left alone: dropping a lock on disconnect would be worse.
- `ser`
- `servo_on(self)`
- `set_aux_bias(self, volts)`
- `set_aux_enabled(self, on)`
- `set_aux_gain(self, g)`
- `set_aux_invert(self, on)`
- `set_aux_max(self, volts)`
- `set_aux_min(self, volts)`
- `set_aux_target(self, volts)`
- `set_backlight(self, level)`
- `set_bn_max(self, mhz)`
- `set_dds_freq(self, mhz)`
- `set_dds_internal(self, on)`
- `set_dds_raw(self, raw)`
- `set_dds_ref_freq(self, mhz)`
- `set_diff_corner(self, hz)`
- `set_ext_ref_bw(self, mhz)`
- `set_front_in_a(self, on)`
- `set_front_in_b(self, on)`
- `set_front_out1(self, on)`
- `set_front_out2(self, on)`
- `set_front_out2_mux(self, val)`
- `set_gain_clamp(self, on)`
- `set_integrator_corner(self, hz)`
- `set_lock_range(self, volts)`
- `set_m1(self, val)`
- `set_m2(self, val)`
- `set_n1(self, val)`
- `set_n2(self, val)`
- `set_pfd_uses_dds(self, on)`
- `set_pll_bias(self, volts)`
- `set_pll_gain(self, db)`
- `set_pll_invert(self, on)`
- `set_pll_limits(self, vmin, vmax, bias=None)` — Set min/max (and optionally bias) in an order that never violates min<max.
- `set_pll_max(self, volts)`
- `set_pll_min(self, volts)`
- `set_ramp(self, on)`
- `set_ramp_adc_gain(self, mode)`
- `set_ramp_channel(self, ch)`
- `set_ramp_freq(self, hz)`
- `set_ramp_points(self, n)`
- `set_ramp_range(self, volts)`
- `set_rear_mux(self, val)`
- `set_servo(self, on)`
- `set_target_beatnote(self, mhz)`
- `set_trigger_in(self, mode)`
- `set_trigger_out(self, mode)`
- `set_volume(self, level)`
- `snapshot(self)`


## `laserlock_addons.laser_lock.sws17101`

JDSU SWS17101 (TUNICS) tunable laser — native ASCII over GPIB (not SCPI).

### class `SWS17101(resource=None, inst=None, wl_min=1500.0, wl_max=1640.0)`

- `close(self)`
- `disable(self)`
- `enable(self, confirm=True)` — Output on. (``confirm`` is accepted for older scripts and ignored.)
- `get_frequency_ghz(self)`
- `get_fsc_ghz(self)` — The last Δf sent (FSC can't be read back).
- `get_power(self)` — Output power in dBm (None while the output is disabled).
- `get_power_limit(self)`
- `get_power_w(self)`
- `get_speed(self)`
- `get_wavelength_nm(self)`
- `has_fsc(self)`
- `identify(self)`
- `is_on(self)`
- `options(self)` — Driver options, plus FSC fine tuning when this laser answered FSC? on connect.
- `output_is_on(self)`
- `output_off(self)`
- `output_on(self, confirm=True)`
- `poll(self)` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `probe_extras(self)`
- `query(self, cmd, settle=0.3, ready_timeout=3.0)`
- `query_float(self, cmd)`
- `safe_state(self)` — Put the instrument in a state that is safe to walk away from.
- `set_coherence_control(self, on)` — Write-only on V4.02; the last value sent is remembered (unverified).
- `set_frequency_ghz(self, ghz)` — Tune by optical frequency: converted to wavelength and set with the confirmed L= command.
- `set_frequency_thz(self, thz)`
- `set_fsc_ghz(self, ghz, test=False)`
- `set_power(self, value, unit='dBm')` — Set the output power. Always written in dBm (0.01 dB resolution), whatever unit is given.
- `set_power_dbm(self, dbm)`
- `set_power_uw(self, uw)`
- `set_power_w(self, watts)`
- `set_speed(self, speed)`
- `set_unit(self, unit)`
- `set_units_dbm(self)`
- `set_units_mw(self)`
- `set_wavelength(self, wl_nm)`
- `set_wavelength_nm(self, wl_nm)`
- `snapshot(self)`
- `step(self, n_steps=1)`
- `stepped_sweep(self, start_nm, stop_nm, step_nm, dwell_s=0.5, callback=None, stop_event=None, confirm=True)`
- `write(self, cmd)`
