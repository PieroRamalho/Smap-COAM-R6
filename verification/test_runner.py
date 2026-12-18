"""A stale completion marker must not bless changed outputs or changed inputs."""
from pathlib import Path
import run_all as runner


def test_workspace_rotation(tmp_path,monkeypatch):
    monkeypatch.setattr(runner,"ROOT",tmp_path)
    archive=tmp_path/"forecast.npz"
    archive.write_bytes(b"checked")
    runs=tmp_path/"runs"
    key="f"*64
    name=runner.workspace_name(runs,2,key,False)
    step={"ok":True,"outputs":{"forecast.npz":runner.sha(archive)}}
    runner.save(runs/name/"manifest.json",dict(fingerprint=key,steps={"energy":step}))
    assert runner.workspace_name(runs,2,key,False)==name
    archive.write_bytes(b"modified")
    different=runner.workspace_name(runs,2,key,False)
    assert different!=name
    assert (runs/name/"manifest.json").exists()
    assert runner.workspace_name(runs,2,key,True)!=different
    assert runner.workspace_name(runs,2,"b"*64,False)!=name


def test_map_sync():
    from verification.write_map import render
    assert (runner.ROOT/"MAP.md").read_text(encoding="utf8")==render()
