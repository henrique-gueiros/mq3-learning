"""Importa para o banco um CSV de sessão gravado sem a ponte.

Uso (de dentro de ``applications/``)::

    python -m coleta.importador ../ml/data/raw/sessions/2026-11-05_p01_perfume_1.csv --caso perfume --participante p01

Os sopros vêm do ``attempts.csv`` (linhas com o mesmo ``session_file``). Um
arquivo já importado (mesmo SHA-256) é recusado, assim como um arquivo que o
``attempts.csv`` associa a outra condição.

``--caso clean_breath`` grava a rodada com um caso só da tela (sopro sem
álcool), para os gráficos separarem esse sopro do ar parado; no
``attempts.csv`` a condição continua ``clean`` ou ``sem_efeito``.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Set, Tuple

from coleta import banco
from coleta.arquivos import ARQUIVO_ATTEMPTS
from coleta.casos import CLASSE_DO_CASO, validar_caso
from coleta.serial_proto import CABECALHO_CSV, CABECALHOS_ACEITOS, Leitura, ler_campos

Sopros = List[Tuple[int, Optional[int]]]

# Casos que só existem na tela: separam no gráfico um tipo de rodada que, para o
# ML, continua com uma das condições da direita (o attempts.csv não muda).
CASOS_DA_TELA = {"clean_breath": {"clean", "sem_efeito"}}  # sopro de quem não bebeu


def ler_csv_sessao(caminho: Path) -> List[Leitura]:
    """Leituras de um CSV no formato do firmware; ``ValueError`` aponta a linha ruim."""
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    if not linhas or linhas[0].strip() not in CABECALHOS_ACEITOS:
        raise ValueError(f"{caminho.name}: cabeçalho diferente do firmware ({CABECALHO_CSV.strip()})")
    leituras = []
    for numero, linha in enumerate(linhas[1:], start=2):
        if not linha.strip():
            continue
        leitura = ler_campos(linha.strip())
        if leitura is None:
            raise ValueError(f"{caminho.name}, linha {numero}: leitura inválida: {linha!r}")
        leituras.append(leitura)
    return leituras


# Linhas que o ``prepare`` escreve e que não são sopro: cada amostra avulsa de um arquivo
# sem álcool e os trios marcados só pela umidade (hipótese, em arquivo de ambiente).
NOTAS_QUE_NAO_SAO_SOPRO = ("uma amostra;", "3 amostras seguidas com umidade")


def sopros_do_attempts(
    attempts: Path, arquivo: str, outros_nomes: Tuple[str, ...] = ()
) -> Tuple[Set[str], Sopros]:
    """Condições e sopros (em ms) que o ``attempts.csv`` registra para um arquivo de sessão.

    Vale o sopro marcado por alguém e o trio de bebida do ``prepare``; amostras avulsas e
    trios de umidade ficam de fora. ``outros_nomes`` são nomes antigos do mesmo arquivo
    (o da placa, como ``leituras_11_alcool.csv``), que o ``prepare`` usa nas bebidas.
    """
    if not attempts.exists():
        return set(), []
    nomes = {arquivo, *outros_nomes}
    condicoes: Set[str] = set()
    sopros: Sopros = []
    with attempts.open(encoding="utf-8", newline="") as entrada:
        for linha in csv.DictReader(entrada):
            if linha["session_file"] not in nomes:
                continue
            if (linha.get("notes") or "").strip().startswith(NOTAS_QUE_NAO_SAO_SOPRO):
                continue
            condicoes.add(linha["condition"])
            fim = linha.get("blow_end_s") or ""
            sopros.append((_ms(linha["blow_start_s"]), _ms(fim) if fim else None))
    return condicoes, sopros


def importar(
    con, caminho: Path, caso: str, participante: str, placa: str, attempts: Path, outros_nomes: Tuple[str, ...] = ()
) -> str:
    """Grava a sessão como uma rodada de origem ``importador`` e devolve o id."""
    aceitas = CASOS_DA_TELA.get(caso, {caso})
    for condicao in aceitas:
        validar_caso(condicao)
    # Depois do ``prepare`` o attempts.csv guarda a classe (sem_efeito/sob_efeito), não o caso.
    aceitas = aceitas | {CLASSE_DO_CASO[condicao] for condicao in aceitas}
    leituras = ler_csv_sessao(caminho)
    condicoes, sopros = sopros_do_attempts(attempts, caminho.name, outros_nomes)
    if condicoes and (len(condicoes) > 1 or not condicoes <= aceitas):
        raise ValueError(
            f"{caminho.name} aparece no attempts.csv com {sorted(condicoes)}, não só {caso!r}; "
            "uma rodada tem um único caso"
        )
    sha = hashlib.sha256(caminho.read_bytes()).hexdigest()
    existente = banco.rodada_por_sha(con, sha)
    if existente:
        # Repetir a importação corrige os sopros de um banco gravado com uma regra antiga.
        banco.trocar_sopros(con, existente, sopros)
        raise ValueError(f"{caminho.name} já importado como rodada {existente}; sopros conferidos")
    rodada = {
        "rodada_id": str(uuid.uuid4()),
        "placa": placa,
        "caso": caso,
        "participante": participante,
        "inicio": datetime.now(timezone.utc).isoformat(),
        "arquivo_sessao": caminho.name,
        "origem": "importador",
        "sha256": sha,
    }
    return banco.importar_rodada(con, rodada, [l.como_dict() for l in leituras], sopros)


def _ms(segundos: str) -> int:
    return round(float(segundos) * 1000)


def main(argv: Optional[List[str]] = None) -> int:
    import psycopg

    from coleta.config import Config

    parser = argparse.ArgumentParser(prog="python -m coleta.importador", description=__doc__.split("\n\n")[0])
    parser.add_argument("csv", type=Path, help="CSV de sessão no formato do firmware")
    parser.add_argument("--caso", required=True)
    parser.add_argument("--participante", required=True)
    parser.add_argument("--placa", help="padrão: PLACA ou placa01")
    parser.add_argument("--attempts", type=Path, default=ARQUIVO_ATTEMPTS)
    args = parser.parse_args(argv)

    config = Config.do_ambiente()
    try:
        with psycopg.connect(config.pg_dsn) as con:
            rodada_id = importar(con, args.csv, args.caso, args.participante, args.placa or config.placa, args.attempts)
    except (ValueError, OSError, psycopg.OperationalError) as erro:
        print(erro, file=sys.stderr)
        return 1
    print(f"Importado: {args.csv.name} → rodada {rodada_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
