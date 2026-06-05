from loglm_evidence.cli import main


def test_cli_status_empty(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["status"]) == 0
