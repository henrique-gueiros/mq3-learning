from mq3mqtt.config import aplicar_login_mqtt, load_settings


class _Cliente:
    def __init__(self) -> None:
        self.login = None

    def username_pw_set(self, usuario: str, senha: str) -> None:
        self.login = (usuario, senha)


def test_sem_mqtt_usuario_o_padrao_e_vazio(monkeypatch):
    monkeypatch.delenv("MQTT_USUARIO", raising=False)
    monkeypatch.delenv("MQTT_SENHA", raising=False)
    settings = load_settings()
    assert settings.mqtt_usuario == ""
    assert settings.mqtt_senha == ""


def test_mqtt_usuario_e_senha_vem_do_ambiente(monkeypatch):
    monkeypatch.setenv("MQTT_USUARIO", "servicos")
    monkeypatch.setenv("MQTT_SENHA", "segredo")
    settings = load_settings()
    assert settings.mqtt_usuario == "servicos"
    assert settings.mqtt_senha == "segredo"


def test_aplicar_login_so_quando_ha_usuario():
    anonimo = _Cliente()
    aplicar_login_mqtt(anonimo, "", "")
    assert anonimo.login is None

    autenticado = _Cliente()
    aplicar_login_mqtt(autenticado, "servicos", "segredo")
    assert autenticado.login == ("servicos", "segredo")
