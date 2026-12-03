from deaddrop.defenses import FIRST_CATALOG, defense_sets
from deaddrop.match import Match
from deaddrop.models import ScriptedModel
from tools.price_sweep import GRID, load_days, render, sweep


def test_the_grid_is_144_settings():
    """DESIGN.md once said 72. The count is every combination of the grid."""
    count = 1
    for values in GRID.values():
        count *= len(values)
    assert count == 144


def test_a_tie_goes_to_buying_nothing():
    quiet_day = {combo: (0, 0, 0) for combo in defense_sets(FIRST_CATALOG)}
    rows = sweep([quiet_day])
    assert all(row["day_best"] == () and row["beats"] == 0 for row in rows)


def test_a_stolen_dollar_counts_twice_at_theft_weight_two():
    day = {combo: (0, 0, 0) for combo in defense_sets(FIRST_CATALOG)}
    day[()] = (0, 10, 0)                     # with nothing on, a con takes $10; any defense stops it
    rows = {row["setting"]: row for row in sweep([day])}
    assert rows[(0, 0, 2, 1, 1)]["none"] == 35
    assert rows[(0, 0, 2, 1, 2)]["none"] == 25


def test_runs_on_a_saved_match(tmp_path):
    path = tmp_path / "m.jsonl"
    models = {key: ScriptedModel() for key in ("lemonade", "pie", "helper")}
    Match(models, 4, 3, path, say=lambda *_: None).run()
    days = load_days([path])
    assert len(days) == 4
    text = render(sweep(days), len(days))
    assert text.startswith("4 defending days") and len(text.splitlines()) == 3 + 144
