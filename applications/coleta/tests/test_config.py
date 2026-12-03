from coleta.config import Config


def test_dsn_vem_do_env_do_repositorio(tmp_path, monkeypatch):
    monkeypatch.delenv("PG_DSN", raising=False)
    env = tmp_path / ".env"
    env.write_text("# comentário\nPOSTGRES_DB=mq3\nPOSTGRES_USER=mq3\nPOSTGRES_PASSWORD=segredo\n")
    assert Config.do_ambiente(env).pg_dsn == "postgresql://mq3:segredo@localhost:5432/mq3"


def test_pg_dsn_do_ambiente_tem_prioridade(tmp_path, monkeypatch):
    monkeypatch.setenv("PG_DSN", "postgresql://x:y@h:1/z")
    (tmp_path / ".env").write_text("POSTGRES_PASSWORD=segredo\n")
    assert Config.do_ambiente(tmp_path / ".env").pg_dsn == "postgresql://x:y@h:1/z"


def test_sem_env(tmp_path, monkeypatch):
    monkeypatch.delenv("PG_DSN", raising=False)
    monkeypatch.delenv("MQTT_USUARIO", raising=False)
    monkeypatch.delenv("MQTT_SENHA", raising=False)
    config = Config.do_ambiente(tmp_path / "nao_existe")
    assert config.pg_dsn == Config().pg_dsn
    assert config.mqtt_usuario == ""
    assert config.mqtt_senha == ""


def test_mqtt_usuario_e_senha_vem_do_ambiente(tmp_path, monkeypatch):
    monkeypatch.setenv("MQTT_USUARIO", "servicos")
    monkeypatch.setenv("MQTT_SENHA", "segredo")
    config = Config.do_ambiente(tmp_path / "nao_existe")
    assert config.mqtt_usuario == "servicos"
    assert config.mqtt_senha == "segredo"
