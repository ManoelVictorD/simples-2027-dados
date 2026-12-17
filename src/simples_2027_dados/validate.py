"""Validação estrita dos CSVs de entrada (fuzz-friendly).

Regra do projeto: valor sem confirmação oficial NÃO entra como fato —
vai para a_verificar.csv ou fica sinalizado como cenário modelado.
Toda linha confirmada carrega fonte_id presente em fontes.csv, com
URL https e datas de publicação e de acesso.
"""
from __future__ import annotations

import csv
import re
from datetime import date
from pathlib import Path

ATIVIDADES = {"comercio_industria", "servicos", "comercio_servicos",
              "caminhoneiro"}
STATUS_VALOR = {"confirmado", "modelado_transicao"}
TIPOS_CALENDARIO = {"prazo", "vigencia", "vencimento"}
MAX_LINHAS = 100_000
MAX_CAMPO = 2_000


class ErroValidacao(ValueError):
    pass


def ler_csv(caminho: Path, colunas: list[str]) -> list[dict]:
    texto = caminho.read_bytes()
    if len(texto) > 5_000_000:
        raise ErroValidacao(f"{caminho.name}: arquivo grande demais")
    try:
        decodificado = texto.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ErroValidacao(f"{caminho.name}: não é UTF-8") from exc
    if "\x00" in decodificado:
        raise ErroValidacao(f"{caminho.name}: contém NUL")
    leitor = csv.DictReader(decodificado.splitlines())
    if leitor.fieldnames != colunas:
        raise ErroValidacao(
            f"{caminho.name}: cabeçalho {leitor.fieldnames} != {colunas}")
    linhas = []
    for i, linha in enumerate(leitor, start=2):
        if i > MAX_LINHAS:
            raise ErroValidacao(f"{caminho.name}: linhas demais")
        if None in linha:  # colunas a mais que o cabeçalho (restkey)
            raise ErroValidacao(f"{caminho.name}:{i}: colunas excedentes")
        for _chave, valor in linha.items():
            if not isinstance(valor, str) or len(valor) > MAX_CAMPO:
                raise ErroValidacao(f"{caminho.name}:{i}: campo inválido")
            # Neutraliza injeção de fórmula em planilha.
            if valor[:1] in ("=", "+", "@") or (
                    valor[:1] == "-"
                    and not re.fullmatch(r"-\d+(\.\d+)?", valor)):
                raise ErroValidacao(f"{caminho.name}:{i}: fórmula suspeita")
        linhas.append({k: v.strip() for k, v in linha.items()})
    return linhas


def _data(valor: str, ctx: str) -> date:
    try:
        return date.fromisoformat(valor)
    except ValueError as exc:
        raise ErroValidacao(f"{ctx}: data inválida {valor!r}") from exc


def _numero(valor: str, ctx: str, minimo: float, maximo: float) -> float:
    try:
        numero = float(valor)
    except ValueError as exc:
        raise ErroValidacao(f"{ctx}: não numérico {valor!r}") from exc
    if not minimo <= numero <= maximo:
        raise ErroValidacao(
            f"{ctx}: fora de [{minimo}, {maximo}]: {numero}")
    return numero


def validar_fontes(linhas: list[dict]) -> dict[str, dict]:
    fontes = {}
    for linha in linhas:
        fid = linha["fonte_id"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", fid):
            raise ErroValidacao(f"fonte_id inválido: {fid!r}")
        if fid in fontes:
            raise ErroValidacao(f"fonte duplicada: {fid}")
        if not linha["url"].startswith("https://"):
            raise ErroValidacao(f"{fid}: URL não é https")
        _data(linha["data_publicacao"], fid)
        _data(linha["data_acesso"], fid)
        fontes[fid] = linha
    if not fontes:
        raise ErroValidacao("nenhuma fonte")
    return fontes


def validar_parcelas(linhas: list[dict], fontes: dict) -> list[dict]:
    vistos = set()
    for linha in linhas:
        ano = int(_numero(linha["ano"], "ano", 2026, 2033))
        if linha["atividade"] not in ATIVIDADES:
            raise ErroValidacao(
                f"atividade inválida: {linha['atividade']!r}")
        chave = (ano, linha["atividade"])
        if chave in vistos:
            raise ErroValidacao(f"parcela duplicada: {chave}")
        vistos.add(chave)
        if linha["status_valor"] not in STATUS_VALOR:
            raise ErroValidacao(
                f"{chave}: status_valor inválido {linha['status_valor']!r}")
        # Confirmado só até 2028: de 2029 em diante, sem valor oficial
        # localizado, a linha é obrigatoriamente cenário modelado.
        if ano >= 2029 and linha["status_valor"] == "confirmado":
            raise ErroValidacao(
                f"{chave}: 2029+ não pode ser 'confirmado' sem fonte oficial")
        if linha["fonte_id"] not in fontes:
            raise ErroValidacao(f"{chave}: fonte_id desconhecida")
        _numero(linha["inss_pct_salario_minimo"], str(chave), 0, 100)
        for campo in ("icms_fixo", "iss_fixo", "cbs_fixo", "ibs_fixo"):
            _numero(linha[campo], f"{chave}:{campo}", 0, 100)
        if not linha["obs"]:
            raise ErroValidacao(f"{chave}: sem observação de origem")
    esperado = {(a, at) for a in range(2026, 2034) for at in ATIVIDADES}
    if vistos != esperado:
        raise ErroValidacao(
            f"cobertura ano×atividade incompleta: faltam "
            f"{sorted(esperado - vistos)}")
    return linhas


def validar_calendario(linhas: list[dict], fontes: dict) -> list[dict]:
    datas = []
    for linha in linhas:
        d = _data(linha["data"], "calendario")
        if not (date(2026, 12, 1) <= d <= date(2027, 3, 31)):
            raise ErroValidacao(f"data fora da janela dez/2026–mar/2027: {d}")
        if linha["tipo"] not in TIPOS_CALENDARIO:
            raise ErroValidacao(f"tipo inválido: {linha['tipo']!r}")
        if linha["fonte_id"] not in fontes:
            raise ErroValidacao("calendário com fonte desconhecida")
        if not linha["evento"] or not linha["quem"]:
            raise ErroValidacao("evento sem descrição ou público")
        datas.append(d)
    if datas != sorted(datas):
        raise ErroValidacao("calendário fora de ordem cronológica")
    return linhas


def validar_cenarios(linhas: list[dict]) -> list[dict]:
    for linha in linhas:
        _numero(linha["recebido_dezembro"], "cenario", 0, 10_000_000)
        _numero(linha["a_receber_31_12"], "cenario", 0, 10_000_000)
        _numero(linha["aliquota_efetiva_pct"], "cenario", 0, 99.99)
        if not linha["rotulo"]:
            raise ErroValidacao("cenário sem rótulo")
    return linhas


def validar_a_verificar(linhas: list[dict], fontes: dict) -> list[dict]:
    for linha in linhas:
        if linha["fonte_consultada"] not in fontes:
            raise ErroValidacao(
                f"{linha['item']}: fonte consultada desconhecida")
        if not linha["motivo"] or not linha["status"]:
            raise ErroValidacao(f"{linha['item']}: sem motivo/status")
        _data(linha["data_consulta"], linha["item"])
    return linhas


COLUNAS = {
    "fontes.csv": ["fonte_id", "titulo", "editor", "url",
                   "data_publicacao", "data_acesso", "tipo"],
    "das_mei_parcelas.csv": [
        "ano", "atividade", "inss_pct_salario_minimo", "icms_fixo",
        "iss_fixo", "cbs_fixo", "ibs_fixo", "status_valor", "fonte_id",
        "obs"],
    "calendario.csv": ["data", "evento", "quem", "tipo", "fonte_id", "obs"],
    "simulacao_cenarios.csv": ["recebido_dezembro", "a_receber_31_12",
                               "aliquota_efetiva_pct", "rotulo"],
    "a_verificar.csv": ["item", "status", "motivo", "fonte_consultada",
                        "data_consulta"],
}


def validar_tudo(raw: Path) -> dict:
    dados: dict = {nome: ler_csv(raw / nome, cols)
             for nome, cols in COLUNAS.items()}
    fontes = validar_fontes(dados["fontes.csv"])
    validar_parcelas(dados["das_mei_parcelas.csv"], fontes)
    validar_calendario(dados["calendario.csv"], fontes)
    validar_cenarios(dados["simulacao_cenarios.csv"])
    validar_a_verificar(dados["a_verificar.csv"], fontes)
    dados["fontes_dict"] = fontes
    return dados
