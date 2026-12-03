from coleta.config import aplicar_login_mqtt


class _Cliente:
    def __init__(self) -> None:
        self.login = None

    def username_pw_set(self, usuario: str, senha: str) -> None:
        self.login = (usuario, senha)


def test_sem_usuario_deixa_o_broker_anonimo():
    cliente = _Cliente()
    aplicar_login_mqtt(cliente, "", "")
    assert cliente.login is None


def test_com_usuario_envia_a_senha():
    cliente = _Cliente()
    aplicar_login_mqtt(cliente, "placa", "segredo")
    assert cliente.login == ("placa", "segredo")
