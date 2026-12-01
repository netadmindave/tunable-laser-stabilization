"""Command-line tool smoke test (simulator)."""


def test_cli_roles_scan_get(tmp_path, capsys):
    from laserlock.cli import main
    s = str(tmp_path / "s.json")
    assert main(["--sim", "--settings", s, "scan", "--save"]) == 0
    assert main(["--sim", "--settings", s, "roles"]) == 0
    assert "laser" in capsys.readouterr().out
    assert main(["--sim", "--settings", s, "--json", "info", "laser"]) == 0
    assert '"identity"' in capsys.readouterr().out


def test_lan_rigol_found_and_section_scan(world, tmp_path):
    import time
    from PySide6.QtWidgets import QApplication
    from laserlock.gui.connections import ConnectionsDialog
    from laserlock.settings import Settings
    app = QApplication.instance() or QApplication([])
    rigol = world.visa_models["USB0::0x1AB1::0x0450::MHO5C283M0017::INSTR"]
    world.add_visa("TCPIP::192.168.1.10::INSTR", rigol, listed=False)
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    dlg = ConnectionsDialog(None, s, simulated=True)
    dlg.rescan("visa")
    t = time.time()
    while dlg.result_scan is None and time.time() - t < 20:
        app.processEvents()
        time.sleep(0.05)
    found = [(f.address, f.bus) for f in dlg.result_scan.found]
    assert ("TCPIP::192.168.1.10::INSTR", "LAN") in found
    assert not any(a.upper().startswith("COM") for a, _ in found)          # VISA only
    dlg.close()
