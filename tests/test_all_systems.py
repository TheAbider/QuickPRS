"""Every count and list of systems has all of them, not only the first of each kind.

Only the first system of a kind starts with its class name in the file, so
counting those misses the rest.  The radio here is built from scratch, so
these run everywhere.
"""

from types import SimpleNamespace

import pytest

from quickprs.builder import create_blank_prs
from quickprs.injector import (
    add_conv_system, add_p25_trunked_system, make_conv_set, make_p25_group,
    make_trunk_set,
)
from quickprs.prs_parser import parse_prs
from quickprs.prs_writer import write_prs
from quickprs.record_types import (
    ConvSystemConfig, P25GroupSet, P25TrkSystemConfig, systems_by_type,
)
from quickprs.templates import get_template_channels

TRUNKED = ["NORTH", "SOUTH"]
CONVENTIONAL = ["Conv 1", "MURS", "INTEROP"]


def build(trunked=TRUNKED):
    prs = create_blank_prs(filename="FIVE.PRS", saved_by="Test")
    for n, name in enumerate(trunked):
        add_p25_trunked_system(
            prs,
            P25TrkSystemConfig(system_name=name, long_name=f"{name} COUNTY",
                               trunk_set_name=name, group_set_name=name,
                               wan_name=name, system_id=100 + n, wacn=1),
            trunk_set=make_trunk_set(name, [(851.0125 + n, 851.0125 + n)]),
            group_set=P25GroupSet(
                name=name, groups=[make_p25_group(100, "DISP", "Dispatch")]))
    for name in CONVENTIONAL[1:]:
        add_conv_system(
            prs, ConvSystemConfig(system_name=name, long_name=f"{name} ALL",
                                  conv_set_name=name),
            conv_set=make_conv_set(name, get_template_channels(name.lower())))
    return prs


@pytest.fixture(scope="module")
def path(tmp_path_factory):
    out = tmp_path_factory.mktemp("systems") / "FIVE.PRS"
    write_prs(build(), str(out))
    return out


@pytest.fixture(scope="module")
def radio(path):
    return parse_prs(str(path))


def test_the_shared_list(radio):
    assert [(label, [r.short_name for r in refs])
            for _cls, label, refs in systems_by_type(radio)] == [
        ("P25 Trunked", TRUNKED), ("Conventional", CONVENTIONAL),
        ("P25 Conv", [])]


def test_statistics(radio):
    from quickprs.validation import compute_statistics, format_statistics
    stats = compute_statistics(radio)
    assert stats["systems"] == {
        "total": 5, "p25_trunked": 2, "conventional": 3, "p25_conv": 0,
        "names": TRUNKED + CONVENTIONAL}
    assert "  Systems: 5 (2 P25 trunked, 3 conventional)" in \
        format_statistics(stats)


def test_a_tone_counts_a_channel_once(radio):
    """The interop channels send and expect the same tone."""
    from quickprs.validation import compute_statistics
    assert compute_statistics(radio)["ctcss_tones"] == {
        "156.7": len(get_template_channels("interop"))}


def test_capacity(radio):
    from quickprs.validation import estimate_capacity
    assert estimate_capacity(radio)["systems"]["used"] == 5


def test_too_long_a_name_on_a_later_system(monkeypatch, radio):
    from quickprs import validation
    monkeypatch.setitem(validation.LIMITS, "short_name_max", 6)
    messages = [m for _s, m in validation._validate_system_counts(radio)]
    assert any("'INTEROP' is 7 chars" in m for m in messages)


def test_too_many_systems(monkeypatch, radio):
    from quickprs import validation
    monkeypatch.setitem(validation.LIMITS, "systems_per_personality", 4)
    messages = [m for _s, m in validation._validate_system_counts(radio)]
    assert any("Total systems (5) exceeds maximum (4)" in m for m in messages)


def test_list_command(path, capsys):
    from quickprs.cli import run_cli
    assert run_cli(["list", str(path), "systems"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "NORTH\tP25 Trunked", "SOUTH\tP25 Trunked", "Conv 1\tConventional",
        "MURS\tConventional", "INTEROP\tConventional"]


def test_info_command(path, capsys):
    from quickprs.cli import run_cli
    assert run_cli(["info", str(path)]) == 0
    out = capsys.readouterr().out
    assert "P25 Trunked (2): NORTH, SOUTH" in out
    assert "Conventional (3): Conv 1, MURS, INTEROP" in out


def test_csv(radio):
    from quickprs.csv_export import collect_system_info
    rows = [(r[0], r[1]) for r in collect_system_info(radio) if r[0]]
    assert rows == [(n, "P25 Trunked") for n in TRUNKED] + \
        [(n, "Conventional") for n in CONVENTIONAL]


def test_markdown(radio):
    from quickprs.export_formats import export_markdown
    text = export_markdown(radio)
    for name in TRUNKED:
        assert f"| {name} | P25 Trunked |" in text
    for name in CONVENTIONAL:
        assert f"| {name} | Conventional |" in text


def test_report_and_card(radio):
    from quickprs.reports import generate_html_report, generate_summary_card
    report = generate_html_report(radio)
    assert "<td>P25 Trunked Systems</td><td>2: NORTH, SOUTH</td>" in report
    assert ("<td>Conventional Systems</td>"
            "<td>3: Conv 1, MURS, INTEROP</td>") in report
    card = generate_summary_card(radio)
    for name in TRUNKED:
        assert f"<td>{name}</td><td>P25 Trunked</td>" in card
    for name in CONVENTIONAL:
        assert f"<td>{name}</td><td>Conventional</td>" in card


def test_search(path):
    from quickprs.search import search_name
    found = [(r["name"], r["detail"]) for r in search_name([path], "south")
             if r["match_type"] == "system"]
    assert ("SOUTH", "P25 Trunked") in found


def test_comparison(radio):
    from quickprs.comparison import REMOVED, compare_prs
    diffs = compare_prs(radio, build(trunked=["NORTH"]))
    assert (REMOVED, "P25 Trunked", "SOUTH", "system removed") in diffs


def test_health_check(radio):
    """Both checks that look at a system's settings look at every system."""
    from quickprs.health_check import run_health_check
    messages = [r[2] for r in run_health_check(radio)]
    for name in TRUNKED:
        assert f"System '{name}' has no Enhanced CC entries" in messages
        assert f"System '{name}' has default Home Unit ID (0)" in messages


def test_unused_sets_know_every_system(radio):
    from quickprs.cleanup import _get_system_config_refs
    assert {n.lower() for n in TRUNKED + CONVENTIONAL} <= \
        _get_system_config_refs(radio)


def test_status_bar(radio):
    pytest.importorskip("tkinter")
    from quickprs.gui.app import QuickPRSApp
    shown = {}
    QuickPRSApp._update_stats(SimpleNamespace(
        prs=radio, stats_label=SimpleNamespace(config=shown.update),
        _parse_sets=lambda: {"groups": [], "trunk": [], "conv": []}))
    assert shown["text"] == "5 sys"
