"use strict";
/* Frame-buster (baseline A7): o GitHub Pages não permite header
   X-Frame-Options; se a página for embutida em iframe de outra origem,
   ela se recusa a renderizar dentro do quadro. */
if (window.top !== window.self) {
  document.documentElement.textContent = "";
  throw new Error("embutido em iframe");
}

var D = window.DADOS;
var A = D.agregados;
var ROTULOS = {
  comercio_industria: "Comércio/indústria",
  servicos: "Serviços",
  comercio_servicos: "Comércio e serviços",
  caminhoneiro: "Caminhoneiro (teto ICMS+ISS)"
};

function esc(valor) {
  return String(valor == null ? "" : valor)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}
function brl(valor) {
  if (valor == null) return "—";
  return Number(valor).toLocaleString("pt-BR",
    { style: "currency", currency: "BRL" });
}
function dataBr(iso) {
  var p = String(iso).split("-");
  return p.length === 3 ? p[2] + "/" + p[1] + "/" + p[0] : iso;
}
function el(id) { return document.getElementById(id); }

el("versao").textContent = "dataset v" + D.versao;
el("gerado").textContent = "gerado em " + dataBr(D.gerado_em);
el("kpi-das2026").textContent = brl(A.das_2026_comercio_servicos);
el("kpi-acrescimo").textContent = "+" + brl(A.acrescimo_fixo_2027);
el("kpi-eventos").textContent = A.eventos_calendario;
el("kpi-reserva").textContent = brl(A.exemplo_publicado.diferenca_reserva);

/* Gráfico: fixos de consumo por ano (comércio e serviços), SVG puro.
   Anos modelados (2029+) com hachura via opacidade e borda tracejada. */
function graficoDas() {
  var linhas = D.das_mei.filter(function (d) {
    return d.atividade === "comercio_servicos";
  });
  var largura = 920, altura = 334, base = 284, topo = 64;
  var maximo = Math.max.apply(null, linhas.map(function (d) {
    return d.fixos_consumo;
  }).concat([1]));
  var passo = (largura - 80) / linhas.length;
  var svg = '<svg viewBox="0 0 ' + largura + " " + altura +
    '" width="100%" role="img" aria-label="Parcelas fixas de consumo do DAS-MEI por ano">';
  linhas.forEach(function (d, i) {
    var h = (base - topo) * d.fixos_consumo / maximo;
    var x = 50 + i * passo, y = base - h;
    var modelado = d.status_valor !== "confirmado";
    svg += '<rect x="' + x + '" y="' + y + '" width="' + (passo - 18) +
      '" height="' + h + '" fill="' + (modelado ? "#9ca3af" : "#14532d") +
      '"' + (modelado ? ' fill-opacity="0.55" stroke="#374151" stroke-dasharray="4 3"' : "") +
      '></rect>';
    svg += '<text x="' + (x + (passo - 18) / 2) + '" y="' + (y - 8) +
      '" text-anchor="middle" font-size="13" font-weight="bold">' +
      esc(brl(d.fixos_consumo)) + "</text>";
    svg += '<text x="' + (x + (passo - 18) / 2) + '" y="' + (base + 22) +
      '" text-anchor="middle" font-size="13">' + d.ano + "</text>";
  });
  svg += '<line x1="40" y1="' + base + '" x2="' + (largura - 20) +
    '" y2="' + base + '" stroke="#1a1f1a" stroke-width="2"></line>';
  svg += '<text x="50" y="18" font-size="13">Fixos de consumo/mês ' +
    '(ICMS+ISS+CBS+IBS, comércio e serviços) — cinza tracejado = ' +
    "cenário modelado</text>";
  return svg + "</svg>";
}
el("grafico-das").innerHTML = graficoDas();

/* Tabela do DAS com salário mínimo e ano ajustáveis */
var anoSel = el("ano-das");
A.anos_cobertos.forEach(function (ano) {
  var op = document.createElement("option");
  op.value = ano; op.textContent = ano;
  if (ano === 2027) op.selected = true;
  anoSel.appendChild(op);
});
function renderDas() {
  var sm = Number(el("salario-minimo").value) || 0;
  if (sm < 0) {
    el("tabela-das").querySelector("tbody").innerHTML =
      '<tr><td colspan="9" class="estado-erro" role="alert">Salário mínimo inválido: informe um valor maior ou igual a zero para recalcular o DAS.</td></tr>';
    return;
  }
  var ano = Number(anoSel.value);
  var linhas = D.das_mei.filter(function (d) { return d.ano === ano; })
    .map(function (d) {
      var inss = sm * d.inss_pct_salario_minimo / 100;
      var total = inss + d.fixos_consumo;
      return "<tr><td>" + esc(ROTULOS[d.atividade]) + "</td><td>" +
        esc(brl(inss)) + "</td><td>" + esc(brl(d.icms_fixo)) +
        "</td><td>" + esc(brl(d.iss_fixo)) + "</td><td>" +
        esc(brl(d.cbs_fixo)) + "</td><td>" + esc(brl(d.ibs_fixo)) +
        "</td><td><strong>" + esc(brl(total)) + "</strong></td><td>" +
        esc(brl(total * 12)) + "</td><td>" +
        esc(d.status_valor.replace(/_/g, " ")) + "</td></tr>";
    }).join("");
  el("tabela-das").querySelector("tbody").innerHTML = linhas;
}
el("salario-minimo").addEventListener("input", renderDas);
anoSel.addEventListener("change", renderDas);
renderDas();

/* Simulador do acerto de caixa */
function renderAcerto() {
  var recebido = Number(el("recebido").value) || 0;
  var aReceber = Number(el("a-receber").value) || 0;
  var aliq = (Number(el("aliquota").value) || 0) / 100;
  if (recebido < 0 || aReceber < 0 || aliq < 0 || aliq > 1) {
    el("resultado-acerto").innerHTML =
      '<span class="estado-erro" role="alert">Valores inválidos: recebido e a receber não podem ser negativos e a alíquota fica entre 0% e 100%.</span>';
    return;
  }
  var sem = recebido * aliq;
  var com = (recebido + aReceber) * aliq;
  var diferenca = com - sem;
  var multiplo = sem > 0 ? (com / sem).toLocaleString("pt-BR",
    { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + "x" : "—";
  el("resultado-acerto").innerHTML =
    "DAS de dezembro sem o acerto: <b>" + esc(brl(sem)) + "</b> · " +
    "com o acerto: <b>" + esc(brl(com)) + "</b> (" + esc(multiplo) +
    ") · diferença a reservar até 20/01/2027: <b>" +
    esc(brl(diferenca)) + "</b>.";
}
["recebido", "a-receber", "aliquota"].forEach(function (id) {
  el(id).addEventListener("input", renderAcerto);
});
renderAcerto();

/* Gráfico do acerto: diferença por a receber, 4 alíquotas */
function graficoAcerto() {
  var aliquotas = [4, 6, 10.56, 16];
  var cores = ["#1d7a44", "#14532d", "#c2410c", "#7c2d12"];
  var largura = 920, altura = 320, base = 270, topo = 40, esquerda = 90;
  var maxX = 200000;
  var maxY = Math.max.apply(null, D.simulacoes.map(function (s) {
    return s.diferenca_reserva;
  }).concat([1]));
  function X(v) { return esquerda + (largura - esquerda - 30) * v / maxX; }
  function Y(v) { return base - (base - topo) * v / maxY; }
  var svg = '<svg viewBox="0 0 ' + largura + " " + altura +
    '" width="100%" role="img" aria-label="Diferença de reserva do acerto por valor a receber">';
  aliquotas.forEach(function (aliq, i) {
    var pontos = D.simulacoes.filter(function (s) {
      return s.aliquota_efetiva_pct === aliq;
    }).map(function (s) {
      return X(s.a_receber_31_12).toFixed(1) + "," +
        Y(s.diferenca_reserva).toFixed(1);
    }).join(" ");
    svg += '<polyline points="' + pontos + '" fill="none" stroke="' +
      cores[i] + '" stroke-width="3"></polyline>';
    svg += '<text x="' + (esquerda + i * 170) + '" y="20" font-size="13" ' +
      'fill="' + cores[i] + '" font-weight="bold">alíquota ' +
      String(aliq).replace(".", ",") + "%</text>";
  });
  svg += '<line x1="' + esquerda + '" y1="' + base + '" x2="' +
    (largura - 20) + '" y2="' + base +
    '" stroke="#1a1f1a" stroke-width="2"></line>';
  svg += '<text x="' + esquerda + '" y="' + (base + 24) +
    '" font-size="12">a receber em 31/12: R$ 0</text>';
  svg += '<text x="' + (largura - 190) + '" y="' + (base + 24) +
    '" font-size="12">R$ 200 mil</text>';
  svg += '<text x="8" y="' + topo + '" font-size="12">reserva até ' +
    esc(brl(maxY)) + "</text>";
  return svg + "</svg>";
}
el("grafico-acerto").innerHTML = graficoAcerto();

/* Calendário com filtro por tipo */
function renderCalendario() {
  var tipo = el("filtro-tipo").value;
  var linhas = D.calendario.filter(function (c) { return !tipo || c.tipo === tipo; });
  if (!linhas.length) {
    el("tabela-calendario").querySelector("tbody").innerHTML =
      '<tr><td colspan="4" class="estado-vazio">Nenhum prazo deste tipo no calendário — troque o filtro para ver os demais.</td></tr>';
    return;
  }
  el("tabela-calendario").querySelector("tbody").innerHTML =
    linhas
      .map(function (c) {
        return "<tr><td>" + esc(dataBr(c.data)) + "</td><td>" +
          esc(c.evento) + "</td><td>" + esc(c.quem) + "</td><td>" +
          esc(c.tipo) + "</td></tr>";
      }).join("");
}
el("filtro-tipo").addEventListener("change", renderCalendario);
renderCalendario();

/* A verificar */
el("tabela-averificar").querySelector("tbody").innerHTML =
  D.a_verificar.map(function (l) {
    return "<tr><td>" + esc(l.item.replace(/-/g, " ")) + "</td><td>" +
      esc(l.status.replace(/_/g, " ")) + "</td><td>" + esc(l.motivo) +
      "</td></tr>";
  }).join("");

/* Estados (A95): carregando sai após montar a página. */
(function estadosUi() {
  var carregando = el("estado-carregando");
  if (carregando) { carregando.remove(); }
})();
