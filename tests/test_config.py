import textwrap

from loglm_evidence.config import load_config


def test_load_config_defaults(tmp_path, monkeypatch):
    cfg_dir = tmp_path / ".config" / "loglm"
    cfg_dir.mkdir(parents=True)
    monkeypatch.setenv("HOME", str(tmp_path))
    cfg = load_config()
    assert cfg.auto_seal is False
    assert cfg.publish.enabled is False


def test_load_config_from_file(tmp_path, monkeypatch):
    cfg_dir = tmp_path / ".config" / "loglm"
    cfg_dir.mkdir(parents=True)
    (cfg_dir / "evidence.yaml").write_text(
        textwrap.dedent(
            """
            auto_seal: true
            publish:
              enabled: true
              remote: git@github.com:USER/repo.git
              branch: main
            """
        )
    )
    monkeypatch.setenv("HOME", str(tmp_path))
    cfg = load_config()
    assert cfg.auto_seal is True
    assert cfg.publish.remote == "git@github.com:USER/repo.git"
