"""Command-line tool smoke test (simulator)."""


def test_cli_roles_scan_get(tmp_path, capsys):
    from laserlock.cli import main
    s = str(tmp_path / "s.json")
    assert main(["--sim", "--settings", s, "scan", "--save"]) == 0
    assert main(["--sim", "--settings", s, "roles"]) == 0
    assert "laser" in capsys.readouterr().out
    assert main(["--sim", "--settings", s, "--json", "info", "laser"]) == 0
    assert '"identity"' in capsys.readouterr().out


def test_lan_address_probed_and_section_scan(world, tmp_path):
    """A LAN address VISA doesn't list is probed on a GPIB/VISA scan (the scope itself is out of the app, so an
    instrument there is listed as found-but-unused or unknown, on bus LAN)."""
    import time
    from PySide6.QtWidgets import QApplication
    from laserlock.gui.connections import ConnectionsDialog
    from laserlock.settings import Settings
    app = QApplication.instance() or QApplication([])
    sa = world.visa_models["GPIB0::18::INSTR"]
    world.add_visa("TCPIP::192.168.1.20::INSTR", sa, listed=False)
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    s.set("visa.lan_addresses", ["TCPIP::192.168.1.20::INSTR"])
    dlg = ConnectionsDialog(None, s, simulated=True)
    dlg.rescan("visa")
    t = time.time()
    while dlg.result_scan is None and time.time() - t < 20:
        app.processEvents()
        time.sleep(0.05)
    seen = [(f.address, f.bus) for f in dlg.result_scan.found + dlg.result_scan.unknown]
    assert ("TCPIP::192.168.1.20::INSTR", "LAN") in seen
    assert not any(a.upper().startswith("COM") for a, _ in seen)          # VISA only
    dlg.close()


def test_about_and_manual(world):
    from PySide6.QtWidgets import QApplication, QTextBrowser
    from laserlock import _build
    from laserlock.gui.help import ManualDialog, about_text
    app = QApplication.instance() or QApplication([])
    assert _build.info()["patch"] == _build.PATCH == 20
    assert "Tunable Laser Stabilization" in about_text() and ">20<" in about_text()
    m = ManualDialog()
    texts = [b.toPlainText() for b in m.findChildren(QTextBrowser)]
    m.close()
    assert len(texts) >= 3 and any("Beat monitor" in t for t in texts)


def test_scope_and_other_lasers_are_out_of_the_app(world):
    from laserlock.addonkit import REGISTRY
    assert "scope" not in REGISTRY.roles and REGISTRY.roles["laser"].kinds == ["hp8168"]
    assert set(REGISTRY.roles) >= {"opl2", "laser", "sa"}
