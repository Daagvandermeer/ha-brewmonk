"""Parser tests against saved page snippets. Run: python -m pytest tests/"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "custom_components" / "brewmonk"))

import parser as p  # noqa: E402

FIX = pathlib.Path(__file__).parent / "fixtures"


def test_brew_active():
    b = p.parse_brew((FIX / "brew_active.html").read_text())
    assert b.id == 26210
    assert b.name == "MidwinterDaags"
    assert (b.step_number, b.step_total) == (3, 11)
    assert b.step == "MASH - Alfa & Beta amylase"
    assert b.next_step == "MASH - Uitmaischen"
    assert b.time_left == 1 * 3600 + 28 * 60 + 45
    assert (b.current_temp, b.target_temp, b.heating_power) == (68.0, 68.0, 1800.0)
    assert b.heating is False
    assert b.paused is False


def test_brew_idle():
    assert p.parse_brew("<html><body>No brew</body></html>") is None


def test_kettle_online():
    html = """<section class="Info"><h2>Brewmonk B-40</h2><dl>
    <dt>Type:</dt><dd>Brewmonk B-40</dd><dt>Power:</dt><dd>2500&nbsp;W</dd>
    <dt>Serialnumber:</dt><dd>ac38</dd><dt>Firmware version:</dt><dd>v3.1.1</dd>
    <dt>Connected to:</dt><dd>
        van-daag -
        <span style="text-transform: uppercase;"><span class="Good">online</span></span>
    </dd>
    <dt>WiFi quality:</dt><dd><span style="text-transform: uppercase;">medium</span></dd>
    </dl></section>"""
    (k,) = p.parse_kettles(html)
    assert (k.serial, k.power, k.network, k.online, k.wifi_quality) == (
        "ac38", 2500.0, "van-daag", True, "medium")
