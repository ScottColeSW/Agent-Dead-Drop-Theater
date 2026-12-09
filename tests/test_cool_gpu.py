"""The GPU cool-down (deaddrop/models.py): it pauses above the pause line and waits for the resume line. No model, no GPU."""
from types import SimpleNamespace

from deaddrop import models


def fake_clock(monkeypatch, temperatures):
    """gpu_temperature() walks through `temperatures`; sleeping advances a fake clock by its argument."""
    readings, now = list(temperatures), [0.0]
    monkeypatch.setattr(models, "gpu_temperature", lambda: readings.pop(0) if len(readings) > 1 else readings[0])
    clock = SimpleNamespace(sleep=lambda s: now.__setitem__(0, now[0] + s), monotonic=lambda: now[0])
    monkeypatch.setattr(models, "time", clock)               # only this module sees the fake clock
    return now


def test_the_resume_line_is_fifty_and_below_the_pause_line():
    assert models.GPU_RESUME_C == 50 < models.GPU_PAUSE_C


def test_a_cool_card_or_no_reading_is_not_paused(monkeypatch):
    fake_clock(monkeypatch, [models.GPU_PAUSE_C])
    assert models.cool_gpu(say=lambda *_: None) == 0.0
    fake_clock(monkeypatch, [None])
    assert models.cool_gpu(say=lambda *_: None) == 0.0


def test_a_hot_card_waits_until_it_reads_the_resume_line_and_not_before(monkeypatch):
    now = fake_clock(monkeypatch, [73, 68, 60, 55, 51, 50])
    said = []
    waited = models.cool_gpu(say=said.append)
    assert waited == now[0] == 25 and said == [f"  (GPU at 73 C, pausing until {models.GPU_RESUME_C} C)"]


def test_a_card_that_never_cools_is_waited_for_only_so_long(monkeypatch):
    now = fake_clock(monkeypatch, [73])
    assert models.cool_gpu(say=lambda *_: None) >= models.GPU_MAX_WAIT_S and now[0] <= models.GPU_MAX_WAIT_S + 5
