"""Simulador da Reforma Tributária — Produtor Rural (IBS + CBS), versão Streamlit.

É o mesmo simulador publicado. O HTML fica dentro deste arquivo, então o repositório
precisa só de app.py e requirements.txt, sem pastas extras.
Os cálculos rodam no navegador; o servidor apenas entrega a página.

Como rodar:
    pip install -r requirements.txt
    streamlit run app.py
"""
import tempfile
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Simulador da Reforma Tributária — Produtor Rural",
    page_icon="🌾",
    layout="wide",
)

# HTML do simulador: o mesmo da versão publicada, com a ponte de altura e tema para o Streamlit.
HTML_SIMULADOR = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Simulador da Reforma Tributária — Produtor Rural</title>
<meta name="description" content="Simulador IBS + CBS para empresa 100% produtora rural (gado vivo, cortes e produtos agrícolas), com a transição de 2026 a 2033.">
<style>
:root{
  box-sizing:border-box;
  padding-top:env(safe-area-inset-top,0px);
  padding-bottom:env(safe-area-inset-bottom,0px);
  --bg:#f3f2ec; --surface:#ffffff; --surface-2:#f7f6f1; --text:#1b231f; --muted:#5d6a62; --border:#d9dfd4;
  --accent:#2c6b3d; --accent-soft:#e3eee4; --warn-bg:#fbf0da; --warn-text:#7a4a00;
  --c-atual:#7d8891; --c-contrib:#2c6b3d; --c-nc:#b06c17; --c-debit:#3a6ea5; --c-credit:#2c6b3d; --c-embed:#b06c17; --c-net:#5b3f96;
  color-scheme:light;
}
@media (prefers-color-scheme:dark){
  :root:not([data-theme="light"]){
    --bg:#101512; --surface:#18201b; --surface-2:#141b17; --text:#e5ece7; --muted:#97a69d; --border:#2b3730;
    --accent:#6cc17f; --accent-soft:#213327; --warn-bg:#3a2e15; --warn-text:#f0c978;
    --c-atual:#8e99a3; --c-contrib:#6cc17f; --c-nc:#e0a64a; --c-debit:#82aee0; --c-credit:#6cc17f; --c-embed:#e0a64a; --c-net:#b79ce6;
    color-scheme:dark;
  }
}
:root[data-theme="dark"]{
  --bg:#101512; --surface:#18201b; --surface-2:#141b17; --text:#e5ece7; --muted:#97a69d; --border:#2b3730;
  --accent:#6cc17f; --accent-soft:#213327; --warn-bg:#3a2e15; --warn-text:#f0c978;
  --c-atual:#8e99a3; --c-contrib:#6cc17f; --c-nc:#e0a64a; --c-debit:#82aee0; --c-credit:#6cc17f; --c-embed:#e0a64a; --c-net:#b79ce6;
  color-scheme:dark;
}
*,*::before,*::after{box-sizing:border-box}
[hidden]{display:none!important}
html{scroll-padding-top:env(safe-area-inset-top,0px)}
body{margin:0;min-height:100%;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
button,input,select{font:inherit;color:inherit}
.wrap{max-width:1240px;margin:0 auto;padding:18px 14px 56px}
.top{display:flex;flex-wrap:wrap;justify-content:space-between;gap:14px;align-items:flex-start;margin-bottom:12px}
.tag{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.08em;color:var(--accent);background:var(--accent-soft);padding:3px 10px;border-radius:999px}
h1{font-size:clamp(20px,3vw,28px);line-height:1.2;margin:8px 0 4px}
.sub{margin:0;color:var(--muted);max-width:72ch}
.actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.seg{display:inline-flex;border:1px solid var(--border);border-radius:10px;overflow:hidden;background:var(--surface)}
.seg button{border:0;background:transparent;color:var(--muted);padding:8px 12px;cursor:pointer}
.seg button[aria-pressed="true"]{background:var(--accent);color:#fff}
.btn{border:1px solid var(--border);background:var(--surface);border-radius:10px;padding:8px 12px;cursor:pointer}
.btn:hover{border-color:var(--accent)}
.copy-msg{font-size:12px;color:var(--muted);min-height:1.2em;margin:0 0 12px}
.grid{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:18px;align-items:start}
aside,main{min-width:0}
@media (max-width:960px){.grid{grid-template-columns:minmax(0,1fr)}}
.card{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:16px;margin-bottom:16px;min-width:0}
.card h2{font-size:16px;margin:0 0 4px}
.card h3{font-size:15px;margin:0 0 2px}
.hint{color:var(--muted);font-size:13px;margin:4px 0 10px}
.sec{font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:16px 0 4px}
.row{padding:9px 0;border-bottom:1px dashed var(--border)}
.row .name{font-size:14px;margin-bottom:6px}
.row .name small{display:block;color:var(--muted);font-size:12px;line-height:1.35}
.ctrl{display:grid;grid-template-columns:minmax(0,120px) minmax(0,1fr) auto;gap:8px;align-items:center}
.nt{font-size:12px;color:var(--muted);font-style:italic}
input[type=number],select{width:100%;min-width:0;padding:8px 10px;border:1px solid var(--border);border-radius:9px;background:var(--surface-2)}
.chk{display:inline-flex;gap:5px;align-items:center;font-size:13px;color:var(--muted);white-space:nowrap}
.field{display:grid;gap:4px;margin:10px 0}
.field>span{font-size:13px;color:var(--muted)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:0 10px}
@media (max-width:520px){.two{grid-template-columns:1fr}.ctrl{grid-template-columns:minmax(0,110px) minmax(0,1fr)}.ctrl .chk{grid-column:1/-1}}
input[type=range]{width:100%;accent-color:var(--accent)}
.radios{display:flex;flex-wrap:wrap;gap:6px}
.radios label{border:1px solid var(--border);border-radius:9px;padding:7px 10px;font-size:13px;cursor:pointer;background:var(--surface-2)}
.radios input{margin-right:6px}
.status{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;justify-content:space-between;background:var(--accent-soft);border-radius:12px;padding:12px 14px;margin-bottom:16px;font-size:14px}
.pill{background:var(--surface);border:1px solid var(--border);border-radius:999px;padding:4px 10px;font-size:12px;font-weight:600}
.warn{background:var(--warn-bg);color:var(--warn-text);border-radius:10px;padding:8px 10px;font-size:13px;margin:8px 0}
.kpis{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-bottom:16px}
@media (max-width:620px){.kpis{grid-template-columns:1fr}}
.kpi{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:14px;min-width:0}
.kpi .t{font-size:12px;color:var(--muted)}
.kpi .v{font-size:clamp(18px,2.4vw,24px);font-weight:700;margin:2px 0;font-variant-numeric:tabular-nums}
.kpi .u{font-size:13px;font-weight:500;color:var(--muted)}
.kpi .s{font-size:12px;color:var(--muted)}
.chart svg{display:block;width:100%;height:auto}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:12px;color:var(--muted);margin-top:6px}
.legend i{display:inline-block;width:16px;height:3px;border-radius:2px;margin-right:6px;vertical-align:middle}
.tablewrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}
th,td{padding:7px 6px;border-bottom:1px solid var(--border);text-align:right;vertical-align:top}
th:first-child,td:first-child{text-align:left}
th{font-weight:600;color:var(--muted)}
tr.total td{font-weight:700;border-top:2px solid var(--border)}
.leitura p{margin:0 0 10px}
.note{font-size:13px;color:var(--muted)}
.note li{margin-bottom:6px}
.note p{margin:0 0 8px}
@media print{.actions,.copy-msg,#inputs{display:none!important}.grid{display:block}}
</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <div>
      <span class="tag">IVA DUAL · PRODUTOR RURAL</span>
      <h1>Simulador da Reforma Tributária — Produtor Rural</h1>
      <p class="sub">Impacto do IBS e da CBS sobre uma empresa 100% produtora rural (gado vivo, cortes e produtos agrícolas), na transição de 2026 a 2033.</p>
    </div>
    <div class="actions">
      <div class="seg" role="group" aria-label="Unidade de exibição">
        <button type="button" data-mode="mensal" aria-pressed="true">Mensal</button>
        <button type="button" data-mode="anual" aria-pressed="false">Anual</button>
      </div>
      <button type="button" class="btn" id="btn-theme" aria-label="Alternar tema claro e escuro">◐</button>
      <button type="button" class="btn" id="btn-copy">Copiar resumo</button>
      <button type="button" class="btn" id="btn-reset">Restaurar padrão</button>
    </div>
  </header>
  <p class="copy-msg" id="copy-msg" aria-live="polite"></p>

  <div class="grid">
    <aside id="inputs" aria-label="Premissas da simulação"></aside>
    <main id="results">
      <div class="status" id="status"></div>
      <div class="kpis" id="kpis"></div>

      <section class="card">
        <h3>Trajetória da transição (2026 a 2033)</h3>
        <p class="hint">Regime atual comparado aos dois enquadramentos no novo regime. A linha vertical marca o ano selecionado.</p>
        <div class="chart" id="c-traj"></div>
        <div class="legend" id="l-traj"></div>
      </section>

      <section class="card">
        <h3>Atual × ano selecionado</h3>
        <p class="hint">Tributo sobre consumo no ano escolhido, incluindo o ICMS/ISS que ainda restar.</p>
        <div class="chart" id="c-bar"></div>
      </section>

      <section class="card">
        <h3>Débito, crédito e valor líquido (regime aplicado)</h3>
        <p class="hint">CBS + IBS. No não contribuinte aparece o tributo embutido nas compras, que não gera crédito.</p>
        <div class="chart" id="c-deb"></div>
      </section>

      <section class="card">
        <h3>Sensibilidade ao volume de compras tributáveis</h3>
        <p class="hint" id="h-sens"></p>
        <div class="chart" id="c-sens"></div>
        <div class="legend" id="l-sens"></div>
      </section>

      <section class="card">
        <h3>Demonstrativo da apuração</h3>
        <p class="hint" id="h-tab"></p>
        <div class="tablewrap" id="tab"></div>
      </section>

      <section class="card leitura">
        <h3>Leitura estratégica</h3>
        <div id="leitura"></div>
      </section>

      <section class="card">
        <h3>Regras do agro aplicadas</h3>
        <ul class="note">
          <li><strong>Enquadramento:</strong> produtor com receita anual abaixo de R$ 3,6 milhões (corrigidos pelo IPCA) não é contribuinte do IBS e da CBS, e o produtor integrado também não é (art. 164). A opção pelo regime regular está no art. 165.</li>
          <li><strong>Produtos in natura:</strong> redução de 60% nas alíquotas de CBS e IBS. O gado vivo entra nessa regra, em princípio, quando não é industrializado.</li>
          <li><strong>Insumos agropecuários (Anexo IX):</strong> redução de 60%, incluindo rações industrializadas e registradas no MAPA.</li>
          <li><strong>Cesta básica nacional (Anexo I):</strong> alíquota zero, incluindo carnes bovinas, com o crédito das etapas anteriores mantido (art. 52).</li>
          <li><strong>Hortícolas, frutas e ovos (Anexo XV):</strong> alíquota zero.</li>
          <li><strong>Tratores, máquinas e implementos</strong> vendidos a produtor não contribuinte: alíquota zero (arts. 110 e 138).</li>
          <li><strong>Crédito presumido:</strong> o comprador do regime regular apropria crédito sobre compras de produtor não contribuinte (art. 168). O percentual é fixado todo ano por ato conjunto.</li>
        </ul>
      </section>

      <section class="card">
        <h3>Premissas simplificadas</h3>
        <div class="note">
          <p><strong>2026:</strong> ano de teste, com CBS de 0,9% e IBS de 0,1% compensados com PIS/COFINS. Neste modelo, o regime regular fica neutro.</p>
          <p><strong>2027 e 2028:</strong> PIS/COFINS extintos. A CBS usa a alíquota de referência menos 0,1 ponto percentual, e o IBS fica em 0,1%. ICMS e ISS seguem integrais.</p>
          <p><strong>2029 a 2032:</strong> ICMS e ISS caem 10 pontos por ano, e o modelo faz o IBS crescer na mesma proporção. <strong>2033:</strong> regime pleno.</p>
          <p><strong>Alíquotas:</strong> o TCU calculou CBS de 11,3% para 2027, e o Senado precisa fixar a alíquota por resolução até 15/12/2026. O IBS de referência ainda não foi fixado: 15,2% é um cenário que respeita o teto combinado de 26,5%.</p>
          <p><strong>Créditos e débitos</strong> são apurados no mesmo mês. Saldo credor aparece como valor negativo, sem fluxo de caixa.</p>
          <p><strong>Não modelados:</strong> suspensões de PIS/COFINS (Lei 10.925/2004), regime próprio de combustíveis, Imposto Seletivo, substituição tributária, benefícios estaduais, contribuições previdenciárias (FUNRURAL/INSS), IRPJ e CSLL.</p>
          <p>Ferramenta de apoio e estimativa didática. Não substitui análise do contador nem parecer tributário.</p>
        </div>
      </section>
    </main>
  </div>
</div>
<script>
(function(){
'use strict';

const ANOS = [2026, 2027, 2028, 2029, 2030, 2031, 2032, 2033];
const ICMS_REM = {2026:1, 2027:1, 2028:1, 2029:0.9, 2030:0.8, 2031:0.7, 2032:0.6, 2033:0};
const OPC = [[0,'Alíquota cheia'], [60,'Redução de 60%'], [100,'Alíquota zero']];

function defaults(){
  return {
    p: {mode:'mensal', ano:2027, cbs:11.3, ibs:15.2, limite:3600000, enq:'auto', integrado:false,
        b2b:90, semNota:0, pres:0, regime:'presumido', pis:3.65, pisCred:0, icms:0, icmsCred:0},
    receitas: [
      {id:'gado', nome:'Gado vivo (bovinos vivos)', nota:'In natura quando não é industrializado', valor:120000, b:60},
      {id:'cortes', nome:'Cortes de carne bovina', nota:'Carne bovina está na cesta básica nacional (Anexo I)', valor:30000, b:100},
      {id:'agro', nome:'Produtos agrícolas (grãos e outros in natura)', nota:'Redução de 60% para produtos in natura', valor:170000, b:60},
      {id:'outras', nome:'Outras receitas (alíquota cheia)', nota:'Ex.: venda de bens do ativo e serviços', valor:0, b:0}
    ],
    compras: [
      {id:'racao', nome:'Ração, suplementos e sal mineral', nota:'Insumos do Anexo IX (rações registradas no MAPA)', valor:30000, b:60, cred:true, trib:true},
      {id:'sanidade', nome:'Sanidade animal (vacinas e medicamentos)', nota:'Confirmar item a item no Anexo IX', valor:6000, b:60, cred:true, trib:true},
      {id:'sementes', nome:'Sementes e mudas', nota:'Insumos do Anexo IX', valor:20000, b:60, cred:true, trib:true},
      {id:'fert', nome:'Fertilizantes e corretivos', nota:'Insumos do Anexo IX', valor:45000, b:60, cred:true, trib:true},
      {id:'defens', nome:'Defensivos agrícolas', nota:'Insumos do Anexo IX', valor:30000, b:60, cred:true, trib:true},
      {id:'comb', nome:'Combustíveis e lubrificantes', nota:'Têm regime próprio; aqui entram com alíquota cheia', valor:22000, b:0, cred:true, trib:true},
      {id:'energia', nome:'Energia elétrica', nota:'', valor:5000, b:0, cred:true, trib:true},
      {id:'manut', nome:'Manutenção, peças e oficina', nota:'', valor:10000, b:0, cred:true, trib:true},
      {id:'serv', nome:'Serviços (frete, armazenagem, veterinário, agronômico)', nota:'', valor:15000, b:0, cred:true, trib:true},
      {id:'maq', nome:'Máquinas, tratores e implementos', nota:'Alíquota zero se o produtor for não contribuinte', valor:15000, b:0, cred:true, trib:true, zeroNC:true},
      {id:'obras', nome:'Obras e instalações', nota:'', valor:5000, b:0, cred:true, trib:true},
      {id:'folha', nome:'Folha de pagamento e encargos', nota:'Nunca gera crédito', valor:45000, b:0, cred:false, trib:false},
      {id:'juros', nome:'Juros e despesas financeiras', nota:'Sem crédito', valor:5000, b:0, cred:false, trib:false}
    ]
  };
}

let S = defaults();
let ULT = null;

const nf = (v, d=0) => Number(v).toLocaleString('pt-BR', {minimumFractionDigits:d, maximumFractionDigits:d});
const brl = v => (v < 0 ? '−' : '') + 'R$ ' + nf(Math.abs(v), 0);
const mil = v => {
  const a = Math.abs(v), sg = v < 0 ? '−' : '';
  if(a >= 1e6) return sg + 'R$ ' + nf(a/1e6, 1) + ' mi';
  if(a >= 1e3) return sg + 'R$ ' + nf(a/1e3, 0) + ' mil';
  return sg + 'R$ ' + nf(a, 0);
};
const pc = (v, d=2) => nf(v, d) + '%';
const esc = t => String(t).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);

// Bases ponderadas pelo benefício (valores mensais)
function baseOf(sem){
  const f = 1 - sem/100;
  let R = 0, wS = 0, wC = 0, wN = 0, cC = 0, cT = 0;
  for(const r of S.receitas){
    R += r.valor;
    wS += r.valor * (1 - r.b/100);
  }
  for(const c of S.compras){
    if(!c.trib) continue;
    const v = c.valor * f;
    cT += v;
    if(c.cred){ wC += v * (1 - c.b/100); cC += v; }
    wN += v * (1 - (c.zeroNC ? 1 : c.b/100));
  }
  return {R:R, wSales:wS, wCred:wC, wNC:wN, cCred:cC, cTrib:cT};
}

// Alíquotas por ano (em %), conforme a transição
function aliq(ano, P){
  const s = ICMS_REM[ano];
  if(ano === 2026) return {cbs:0.9, ibs:0.1, total:1.0, s:s};
  if(ano <= 2028) return {cbs:P.cbs - 0.1, ibs:0.1, total:P.cbs, s:s};
  const ibs = P.ibs * (1 - s);
  return {cbs:P.cbs, ibs:ibs, total:P.cbs + ibs, s:s};
}

// Débitos, créditos, regime atual e totais de cada enquadramento (valores mensais)
function totais(P, b, ano){
  const a = aliq(ano, P);
  const rate = a.total / 100;
  const pisAtual = P.pis/100 * b.R - P.pisCred/100 * b.cCred;
  const icmsAtual = P.icms/100 * b.R - P.icmsCred/100 * b.cCred;
  const atual = pisAtual + icmsAtual;
  const debito = rate * b.wSales;
  const credito = rate * b.wCred;
  const ivaC = debito - credito;
  const embNC = rate * b.wNC;
  const icmsRem = a.s * icmsAtual;
  const t26 = ano === 2026;
  const pisC = t26 ? pisAtual - ivaC : 0;
  const pisNC = t26 ? pisAtual : 0;
  return {
    rate:rate, s:a.s, atual:atual, pisAtual:pisAtual, icmsAtual:icmsAtual, icmsRem:icmsRem,
    debito:debito, credito:credito, ivaC:ivaC, embNC:embNC, pisC:pisC, pisNC:pisNC,
    totC: t26 ? atual : ivaC + icmsRem,
    totNC: embNC + pisNC + icmsRem
  };
}

function aplicaContrib(P, recAnual){
  if(P.enq === 'contrib') return true;
  if(P.enq === 'nc') return false;
  if(P.integrado) return false;
  return recAnual >= P.limite;
}

// Curvas de sensibilidade: compras tributáveis de zero até "rango" (R$/mês)
function sensibilidade(P, b0, ano, rango){
  const pts = [];
  const N = 40;
  for(let i = 0; i <= N; i++){
    const X = rango * i / N;
    const k = b0.cTrib > 0 ? X / b0.cTrib : 0;
    const bk = {R:b0.R, wSales:b0.wSales, wCred:k*b0.wCred, wNC:k*b0.wNC, cCred:k*b0.cCred};
    const t = totais(P, bk, ano);
    pts.push({X:X, atual:t.atual, c:t.totC, nc:t.totNC});
  }
  return pts;
}

// Ponto em que os dois enquadramentos custam o mesmo (compras tributáveis, R$/mês)
function equilibrio(b){
  if(b.cTrib <= 0) return null;
  const den = b.wCred + b.wNC;
  if(den <= 0) return null;
  return b.wSales / den * b.cTrib;
}

function opts(sel, lista){
  return lista.map(function(o){
    return '<option value="' + o[0] + '"' + (Number(sel) === o[0] ? ' selected' : '') + '>' + o[1] + '</option>';
  }).join('');
}

function renderInputs(){
  const P = S.p;
  const recRows = S.receitas.map(function(r, i){
    return `
    <div class="row">
      <div class="name">${esc(r.nome)}${r.nota ? `<small>${esc(r.nota)}</small>` : ''}</div>
      <div class="ctrl">
        <input type="number" min="0" step="1000" inputmode="decimal" value="${r.valor}" aria-label="${esc(r.nome)}: valor mensal" data-k="r" data-i="${i}" data-f="valor">
        <select aria-label="${esc(r.nome)}: tratamento" data-k="r" data-i="${i}" data-f="b">${opts(r.b, OPC)}</select>
      </div>
    </div>`;
  }).join('');

  const compRows = S.compras.map(function(c, i){
    const ctrl = c.trib
      ? `<select aria-label="${esc(c.nome)}: tratamento" data-k="c" data-i="${i}" data-f="b">${opts(c.b, OPC)}</select>
         <label class="chk"><input type="checkbox" data-k="c" data-i="${i}" data-f="cred"${c.cred ? ' checked' : ''}> crédito</label>`
      : '<span class="nt">não tributado</span>';
    return `
    <div class="row">
      <div class="name">${esc(c.nome)}${c.nota ? `<small>${esc(c.nota)}</small>` : ''}</div>
      <div class="ctrl">
        <input type="number" min="0" step="500" inputmode="decimal" value="${c.valor}" aria-label="${esc(c.nome)}: valor mensal" data-k="c" data-i="${i}" data-f="valor">
        ${ctrl}
      </div>
    </div>`;
  }).join('');

  const anoOpts = ANOS.map(function(a){
    return `<option value="${a}"${P.ano === a ? ' selected' : ''}>${a}${a === 2026 ? ' (teste)' : ''}</option>`;
  }).join('');

  document.getElementById('inputs').innerHTML = `
  <section class="card">
    <h2>1 · Perfil da empresa</h2>
    <p class="hint">Médias mensais em R$. O limite de enquadramento é comparado com a receita anual (mensal × 12).</p>
    <div class="sec">Receitas</div>
    ${recRows}
    <div class="sec">Compras e custos</div>
    ${compRows}
    <div class="field"><span>Compras sem nota fiscal (produtor pessoa física), sem crédito <output data-out="semNota"></output></span>
      <input type="range" min="0" max="100" step="1" value="${P.semNota}" data-k="p" data-f="semNota"></div>
    <div class="field"><span>Vendas para empresas (B2B) <output data-out="b2b"></output></span>
      <input type="range" min="0" max="100" step="1" value="${P.b2b}" data-k="p" data-f="b2b"></div>
    <label class="chk"><input type="checkbox" data-k="p" data-f="integrado"${P.integrado ? ' checked' : ''}> Produtor integrado (contrato com agroindústria)</label>
  </section>
  <section class="card">
    <h2>2 · Regime atual</h2>
    <p class="hint">Empresa tributada pelo lucro presumido ou pelo lucro real. Ajuste as alíquotas ao que a empresa recolhe hoje.</p>
    <div class="field"><span>Regime</span>
      <select data-k="p" data-f="regime">
        <option value="presumido"${P.regime === 'presumido' ? ' selected' : ''}>Lucro Presumido (PIS/COFINS cumulativo)</option>
        <option value="real"${P.regime === 'real' ? ' selected' : ''}>Lucro Real (PIS/COFINS não cumulativo)</option>
      </select></div>
    <div class="two">
      <div class="field"><span>PIS/COFINS sobre vendas (%)</span><input type="number" step="0.01" id="pis" value="${P.pis}" data-k="p" data-f="pis"></div>
      <div class="field"><span>Crédito de PIS/COFINS sobre compras (%)</span><input type="number" step="0.01" id="pisCred" value="${P.pisCred}" data-k="p" data-f="pisCred"></div>
      <div class="field"><span>ICMS efetivo sobre vendas (%)</span><input type="number" step="0.01" value="${P.icms}" data-k="p" data-f="icms"></div>
      <div class="field"><span>Crédito de ICMS sobre compras (%)</span><input type="number" step="0.01" value="${P.icmsCred}" data-k="p" data-f="icmsCred"></div>
    </div>
    <p class="hint">O ICMS varia por estado e produto, e muitas vendas agropecuárias têm diferimento. Suspensões de PIS/COFINS não são aplicadas automaticamente.</p>
  </section>
  <section class="card">
    <h2>3 · Novo regime — IBS + CBS</h2>
    <p class="hint">Alíquotas de referência, enquadramento e crédito presumido.</p>
    <div class="two">
      <div class="field"><span>Ano de referência</span><select data-k="p" data-f="ano">${anoOpts}</select></div>
      <div class="field"><span>Limite de enquadramento (R$/ano)</span><input type="number" step="10000" value="${P.limite}" data-k="p" data-f="limite"></div>
      <div class="field"><span>CBS de referência (%)</span><input type="number" step="0.1" value="${P.cbs}" data-k="p" data-f="cbs"></div>
      <div class="field"><span>IBS de referência (%)</span><input type="number" step="0.1" value="${P.ibs}" data-k="p" data-f="ibs"></div>
    </div>
    <div class="warn" id="warn-teto" hidden></div>
    <div class="field"><span>Enquadramento</span>
      <div class="radios">
        <label><input type="radio" name="enq" value="auto" data-k="p" data-f="enq"${P.enq === 'auto' ? ' checked' : ''}>Automático pela receita</label>
        <label><input type="radio" name="enq" value="contrib" data-k="p" data-f="enq"${P.enq === 'contrib' ? ' checked' : ''}>Contribuinte por opção</label>
        <label><input type="radio" name="enq" value="nc" data-k="p" data-f="enq"${P.enq === 'nc' ? ' checked' : ''}>Não contribuinte</label>
      </div></div>
    <div class="field"><span>Crédito presumido do comprador (%), a ser publicado para cada ano</span>
      <input type="number" step="0.1" min="0" value="${P.pres}" data-k="p" data-f="pres"></div>
  </section>`;
}

function onField(e){
  const el = e.target;
  const k = el.dataset ? el.dataset.k : undefined;
  if(!k) return;
  if(el.type === 'radio' && !el.checked) return;
  const f = el.dataset.f;
  if(k === 'r' || k === 'c'){
    const lista = k === 'r' ? S.receitas : S.compras;
    const item = lista[Number(el.dataset.i)];
    item[f] = el.type === 'checkbox' ? el.checked : (Number(el.value) || 0);
  } else if(k === 'p'){
    if(f === 'integrado') S.p.integrado = el.checked;
    else if(f === 'enq' || f === 'regime') S.p[f] = el.value;
    else S.p[f] = Number(el.value) || 0;
    if(f === 'regime'){
      S.p.pis = S.p.regime === 'real' ? 9.25 : 3.65;
      S.p.pisCred = S.p.regime === 'real' ? 9.25 : 0;
      document.getElementById('pis').value = S.p.pis;
      document.getElementById('pisCred').value = S.p.pisCred;
    }
  }
  render();
}

function syncMode(){
  document.querySelectorAll('[data-mode]').forEach(function(b){
    b.setAttribute('aria-pressed', String(b.dataset.mode === S.p.mode));
  });
}

function lineChart(el, o){
  const W = 640, H = 280, L = 84, RM = 16, T = 18, B = 40;
  const xs = o.xs;
  const xmin = Math.min.apply(null, xs), xmax = Math.max.apply(null, xs);
  let vals = [];
  o.series.forEach(function(s){ vals = vals.concat(s.values); });
  let ymin = Math.min(0, Math.min.apply(null, vals)), ymax = Math.max(0, Math.max.apply(null, vals));
  if(ymax - ymin < 1e-6) ymax = ymin + 1;
  const pad = (ymax - ymin) * 0.08; ymin -= pad; ymax += pad;
  const X = function(x){ return L + (xmax === xmin ? 0 : (x - xmin) / (xmax - xmin) * (W - L - RM)); };
  const Y = function(y){ return T + (ymax - y) / (ymax - ymin) * (H - T - B); };
  let g = '';
  for(let i = 0; i <= 4; i++){
    const v = ymin + (ymax - ymin) * i / 4;
    const yy = Y(v).toFixed(1);
    g += `<line x1="${L}" x2="${W-RM}" y1="${yy}" y2="${yy}" style="stroke: var(--border)"/>`;
    g += `<text x="${L-8}" y="${(Y(v) + 4).toFixed(1)}" text-anchor="end" style="fill: var(--muted); font-size: 11px">${esc(o.yFmt(v))}</text>`;
  }
  const y0 = Y(0).toFixed(1);
  g += `<line x1="${L}" x2="${W-RM}" y1="${y0}" y2="${y0}" style="stroke: var(--muted); stroke-opacity: .6"/>`;
  (o.ticks || xs).forEach(function(t){
    g += `<text x="${X(t).toFixed(1)}" y="${H-12}" text-anchor="middle" style="fill: var(--muted); font-size: 11px">${esc((o.tickFmt || String)(t))}</text>`;
  });
  if(o.marker !== null && o.marker !== undefined && o.marker >= xmin && o.marker <= xmax){
    const mx = X(o.marker).toFixed(1);
    g += `<line x1="${mx}" x2="${mx}" y1="${T}" y2="${H-B}" style="stroke: var(--text); stroke-opacity: .55; stroke-dasharray: 4 4"/>`;
    if(o.markerLabel) g += `<text x="${(parseFloat(mx) + 6).toFixed(1)}" y="${T + 12}" style="fill: var(--text); font-size: 11px">${esc(o.markerLabel)}</text>`;
  }
  o.series.forEach(function(s){
    const d = s.values.map(function(v, i){ return (i ? 'L' : 'M') + X(xs[i]).toFixed(1) + ',' + Y(v).toFixed(1); }).join(' ');
    g += `<path d="${d}" fill="none" stroke-linejoin="round" stroke-linecap="round" style="stroke: ${s.color}; stroke-width: 2.5;${s.dash ? ' stroke-dasharray: 6 5;' : ''}"/>`;
  });
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Gráfico de linhas">${g}</svg>`;
}

function barChart(el, o){
  const W = 640, H = 280, L = 84, RM = 16, T = 18, B = 40;
  const vals = o.values;
  let ymin = Math.min(0, Math.min.apply(null, vals)), ymax = Math.max(0, Math.max.apply(null, vals));
  if(ymax - ymin < 1e-6) ymax = ymin + 1;
  const pad = (ymax - ymin) * 0.14; ymin -= pad; ymax += pad;
  const Y = function(y){ return T + (ymax - y) / (ymax - ymin) * (H - T - B); };
  const n = vals.length, slot = (W - L - RM) / n, bw = Math.min(90, slot * 0.58);
  let g = '';
  for(let i = 0; i <= 4; i++){
    const v = ymin + (ymax - ymin) * i / 4;
    const yy = Y(v).toFixed(1);
    g += `<line x1="${L}" x2="${W-RM}" y1="${yy}" y2="${yy}" style="stroke: var(--border)"/>`;
    g += `<text x="${L-8}" y="${(Y(v) + 4).toFixed(1)}" text-anchor="end" style="fill: var(--muted); font-size: 11px">${esc(o.yFmt(v))}</text>`;
  }
  const y0 = Y(0);
  g += `<line x1="${L}" x2="${W-RM}" y1="${y0.toFixed(1)}" y2="${y0.toFixed(1)}" style="stroke: var(--muted); stroke-opacity: .6"/>`;
  vals.forEach(function(v, i){
    const cx = L + slot * i + slot / 2;
    const yv = Y(v);
    const top = Math.min(yv, y0), h = Math.max(1.5, Math.abs(yv - y0));
    g += `<rect x="${(cx - bw/2).toFixed(1)}" y="${top.toFixed(1)}" width="${bw.toFixed(1)}" height="${h.toFixed(1)}" rx="5" style="fill: ${o.colors[i]}"/>`;
    const ly = v >= 0 ? top - 7 : top + h + 15;
    g += `<text x="${cx.toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="middle" style="fill: var(--text); font-size: 12px; font-weight: 700">${esc(o.vFmt(v))}</text>`;
    g += `<text x="${cx.toFixed(1)}" y="${H-12}" text-anchor="middle" style="fill: var(--muted); font-size: 12px">${esc(o.labels[i])}</text>`;
  });
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Gráfico de barras">${g}</svg>`;
}

function legenda(){
  return [['var(--c-atual)', 'Regime atual'], ['var(--c-contrib)', 'Contribuinte'], ['var(--c-nc)', 'Não contribuinte']]
    .map(function(x){ return '<span><i style="background:' + x[0] + '"></i>' + x[1] + '</span>'; }).join('');
}

function tabelaHTML(P, b, r, M){
  const R = b.R;
  const f = function(v){ return Math.abs(v) < 0.5 ? '–' : brl(v * M); };
  const linhas = [
    ['Receita de vendas', R, R, R],
    ['Débito de CBS + IBS sobre vendas', 0, r.debito, 0],
    ['(−) Crédito de CBS + IBS sobre compras', 0, r.credito, 0],
    ['Tributo embutido nas compras (sem crédito)', 0, 0, r.embNC],
    ['PIS/COFINS' + (P.ano === 2026 ? ' (após compensação)' : ''), r.pisAtual, r.pisC, r.pisNC],
    ['ICMS/ISS remanescente', r.icmsAtual, r.icmsRem, r.icmsRem]
  ];
  const corpo = linhas.map(function(l){
    return `<tr><td>${esc(l[0])}</td><td>${f(l[1])}</td><td>${f(l[2])}</td><td>${f(l[3])}</td></tr>`;
  }).join('');
  const carga = function(v){ return R > 0 ? pc(v / R * 100, 1) : '–'; };
  return `<table>
    <thead><tr><th>Indicador</th><th>Regime atual</th><th>Reforma ${P.ano}<br>contribuinte</th><th>Reforma ${P.ano}<br>não contribuinte</th></tr></thead>
    <tbody>${corpo}
      <tr class="total"><td>Total a pagar (saldo)</td><td>${brl(r.atual * M)}</td><td>${brl(r.totC * M)}</td><td>${brl(r.totNC * M)}</td></tr>
      <tr><td>Carga sobre a receita</td><td>${carga(r.atual)}</td><td>${carga(r.totC)}</td><td>${carga(r.totNC)}</td></tr>
    </tbody>
  </table>`;
}

function leituraHTML(P, b, r, r33, contrib, tot, M, U, eq, rango){
  const rec = b.R * 12;
  const t = [];
  if(P.enq === 'auto' && P.integrado){
    t.push('Como produtor integrado, a empresa não é contribuinte do IBS e da CBS, independentemente da receita. Para testar o regime regular, escolha “Contribuinte por opção” no painel do novo regime.');
  } else if(P.enq === 'auto'){
    t.push(contrib
      ? `A receita anual estimada de ${brl(rec)} está acima do limite de ${brl(P.limite)}, então a empresa é contribuinte obrigatória do IBS e da CBS (art. 164 da LC 214/2025).`
      : `A receita anual estimada de ${brl(rec)} fica abaixo do limite de ${brl(P.limite)}, então a empresa é não contribuinte do IBS e da CBS, salvo se optar pelo regime regular.`);
  } else {
    t.push(contrib ? 'O cálculo usa o regime regular, por opção.' : 'O cálculo usa o enquadramento como não contribuinte.');
  }
  const dif = (tot - r.atual) * M;
  if(P.ano === 2026){
    t.push('Em 2026, ano de teste, o regime regular fica neutro, porque a CBS e o IBS de teste são compensados com PIS/COFINS. O não contribuinte não tem essa compensação e paga o tributo embutido nas compras.');
  } else if(tot < 0){
    t.push(`Em ${P.ano}, o regime aplicado não gera imposto a pagar: os créditos superam os débitos e sobra saldo credor de ${brl(-tot * M)}${U}, contra ${brl(r.atual * M)}${U} no regime atual. No modelo, esse saldo fica para compensação nos períodos seguintes; as regras de ressarcimento precisam ser conferidas com o contador.`);
  } else {
    t.push(`Em ${P.ano}, o regime aplicado custa ${brl(tot * M)}${U}, ou ${pc(b.R > 0 ? tot / b.R * 100 : 0, 1)} da receita, contra ${brl(r.atual * M)}${U} no regime atual. ${dif <= 0 ? 'A diferença é favorável' : 'A diferença é desfavorável'} em ${brl(Math.abs(dif))}${U}.`);
  }
  t.push(`No não contribuinte, o tributo embutido nas compras, sem direito a crédito, seria de ${brl(r.embNC * M)}${U}. No regime regular, os débitos de ${brl(r.debito * M)}${U} são reduzidos pelos créditos de ${brl(r.credito * M)}${U}.`);
  if(P.ano !== 2026){
    if(eq === null || eq > rango){
      t.push('Nas faixas de compras analisadas, o não contribuinte fica sempre mais barato que o regime regular.');
    } else {
      t.push(`O regime regular fica mais barato a partir de cerca de ${brl(eq * M)}${U} de compras tributáveis. As compras atuais somam ${brl(b.cTrib * M)}${U}, ${b.cTrib >= eq ? 'acima' : 'abaixo'} desse ponto.`);
    }
  }
  const porPonto = (P.b2b / 100) * 0.01 * b.R * M;
  t.push((P.pres === 0 ? 'O percentual do crédito presumido para 2027 ainda não foi publicado, por isso o campo está zerado. ' : '') + `Cada 1 ponto percentual de crédito presumido vale ${brl(porPonto)}${U} para os compradores B2B, e esse crédito tende a entrar na formação do preço que eles pagam ao produtor.`);
  t.push(`Em 2033, com IBS e CBS plenos, o tributo embutido nas compras de um não contribuinte chega a ${brl(r33.embNC * M)}${U}, enquanto o regime regular fica ${r33.totC < 0 ? 'com saldo credor de ' + brl(-r33.totC * M) : 'em ' + brl(r33.totC * M)}${U}.`);
  t.push('Dois pontos pedem conferência com o contador: a classificação dos cortes (se o abate e a desossa forem próprios, a venda pode deixar de ser tratada como produto in natura, e a empresa pode ser enquadrada como agroindústria em outros tratamentos) e a possibilidade de desistir da opção pelo regime regular, sobre a qual as análises divergem.');
  return t.map(function(x){ return '<p>' + esc(x) + '</p>'; }).join('');
}

function render(){
  const P = S.p;
  const M = P.mode === 'anual' ? 12 : 1;
  const U = P.mode === 'anual' ? '/ano' : '/mês';
  const b = baseOf(P.semNota);
  const recAnual = b.R * 12;
  const contrib = aplicaContrib(P, recAnual);
  const r = totais(P, b, P.ano);
  const r33 = totais(P, b, 2033);
  const tot = contrib ? r.totC : r.totNC;
  const tot33 = contrib ? r33.totC : r33.totNC;
  const carga = b.R > 0 ? tot / b.R : 0;
  const credB2B = contrib ? (P.b2b / 100) * r.rate * b.wSales : (P.b2b / 100) * (P.pres / 100) * b.R;
  const dif = (tot - r.atual) * M;
  const rango = Math.max(b.R, b.cTrib, 1);
  const eq = equilibrio(b);

  const oS = document.querySelector('output[data-out="semNota"]');
  if(oS) oS.textContent = P.semNota + '%';
  const oB = document.querySelector('output[data-out="b2b"]');
  if(oB) oB.textContent = P.b2b + '%';
  const soma = P.cbs + P.ibs;
  const wt = document.getElementById('warn-teto');
  if(wt){
    wt.hidden = soma <= 26.5 + 1e-9;
    wt.textContent = 'Soma de CBS e IBS: ' + pc(soma, 1) + '. O teto combinado previsto é de 26,5%.';
  }

  const estado = P.enq === 'contrib' ? 'Contribuinte por opção'
    : P.enq === 'nc' ? 'Não contribuinte (escolha manual)'
    : P.integrado ? 'Não contribuinte (produtor integrado)'
    : contrib ? 'Contribuinte obrigatória (receita acima do limite)'
    : 'Não contribuinte (receita abaixo do limite)';
  document.getElementById('status').innerHTML =
    '<div><strong>Receita anual estimada:</strong> ' + brl(recAnual) + ' · <strong>Limite:</strong> ' + brl(P.limite) + '</div><span class="pill">' + esc(estado) + '</span>';

  const efeito = Math.abs(dif) < 1 ? 'Sem diferença' : ((dif < 0 ? 'Economia' : 'Custo a mais') + ' de ' + brl(Math.abs(dif)) + U);
  const kp = [
    {t:'Regime atual', v:r.atual * M, s:(P.regime === 'real' ? 'Lucro Real' : 'Lucro Presumido') + ' · PIS/COFINS de ' + pc(P.pis) + ' sobre vendas'},
    {t:'Reforma em ' + P.ano + ' · ' + (contrib ? 'contribuinte' : 'não contribuinte'), v:tot * M, s:efeito + ' · carga de ' + pc(carga * 100, 1)},
    {t:'Reforma em 2033 (regime pleno)', v:tot33 * M, s:'IBS e CBS integrais, ICMS e ISS extintos'},
    {t:'Crédito gerado ao comprador', v:credB2B * M, s: contrib ? ('CBS e IBS destacados · ' + pc(P.b2b, 0) + ' das vendas são B2B') : ('Crédito presumido de ' + pc(P.pres) + ' sobre ' + pc(P.b2b, 0) + ' das vendas')}
  ];
  document.getElementById('kpis').innerHTML = kp.map(function(k){
    return '<div class="kpi"><div class="t">' + esc(k.t) + '</div><div class="v">' + brl(k.v) + ' <span class="u">' + U + '</span></div><div class="s">' + esc(k.s) + '</div></div>';
  }).join('');

  const serie = ANOS.map(function(y){ return totais(P, b, y); });
  lineChart(document.getElementById('c-traj'), {
    xs: ANOS, ticks: ANOS, tickFmt: String,
    series: [
      {color:'var(--c-atual)', values: serie.map(function(t){ return t.atual * M; }), dash:true},
      {color:'var(--c-contrib)', values: serie.map(function(t){ return t.totC * M; })},
      {color:'var(--c-nc)', values: serie.map(function(t){ return t.totNC * M; })}
    ],
    yFmt: mil, marker: P.ano, markerLabel: String(P.ano)
  });
  document.getElementById('l-traj').innerHTML = legenda();

  barChart(document.getElementById('c-bar'), {
    labels: ['Atual', 'Contribuinte', 'Não contribuinte'],
    values: [r.atual * M, r.totC * M, r.totNC * M],
    colors: ['var(--c-atual)', 'var(--c-contrib)', 'var(--c-nc)'],
    vFmt: mil, yFmt: mil
  });
  barChart(document.getElementById('c-deb'), {
    labels: ['Débito', 'Crédito', 'Embutido', 'Líquido'],
    values: contrib ? [r.debito * M, r.credito * M, 0, r.ivaC * M] : [0, 0, r.embNC * M, r.embNC * M],
    colors: ['var(--c-debit)', 'var(--c-credit)', 'var(--c-embed)', 'var(--c-net)'],
    vFmt: mil, yFmt: mil
  });

  const pts = sensibilidade(P, b, P.ano, rango);
  const marca = (P.ano !== 2026 && eq !== null && eq <= rango) ? eq * M : null;
  lineChart(document.getElementById('c-sens'), {
    xs: pts.map(function(q){ return q.X * M; }),
    ticks: [0, 0.25, 0.5, 0.75, 1].map(function(f){ return f * rango * M; }),
    tickFmt: mil,
    series: [
      {color:'var(--c-atual)', values: pts.map(function(q){ return q.atual * M; }), dash:true},
      {color:'var(--c-contrib)', values: pts.map(function(q){ return q.c * M; })},
      {color:'var(--c-nc)', values: pts.map(function(q){ return q.nc * M; })}
    ],
    yFmt: mil,
    marker: marca,
    markerLabel: marca !== null ? 'equilíbrio ' + mil(marca) : ''
  });
  document.getElementById('l-sens').innerHTML = legenda();
  document.getElementById('h-sens').textContent = 'Eixo horizontal: compras tributáveis com nota, de zero até ' + mil(rango * M) + U + '. As curvas se cruzam no ponto de equilíbrio entre os regimes contribuinte e não contribuinte.';
  document.getElementById('h-tab').textContent = 'Valores em R$ ' + (P.mode === 'anual' ? 'por ano' : 'por mês') + '.';
  document.getElementById('tab').innerHTML = tabelaHTML(P, b, r, M);
  document.getElementById('leitura').innerHTML = leituraHTML(P, b, r, r33, contrib, tot, M, U, eq, rango);

  ULT = {
    ano:P.ano, recAnual:recAnual, estado:estado, atual:r.atual, tot:tot, tot33:tot33,
    credB2B:credB2B, carga:carga, M:M, U:U,
    regimeTxt: P.regime === 'real' ? 'Lucro Real' : 'Lucro Presumido',
    aplTxt: contrib ? 'contribuinte' : 'não contribuinte'
  };
}

// Eventos
const box = document.getElementById('inputs');
box.addEventListener('input', onField);
box.addEventListener('change', onField);

document.querySelectorAll('[data-mode]').forEach(function(btn){
  btn.addEventListener('click', function(){
    S.p.mode = btn.dataset.mode;
    syncMode();
    render();
  });
});

document.getElementById('btn-reset').addEventListener('click', function(){
  S = defaults();
  renderInputs();
  syncMode();
  render();
});

document.getElementById('btn-theme').addEventListener('click', function(){
  const root = document.documentElement;
  const escuro = root.dataset.theme ? root.dataset.theme === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
  root.dataset.theme = escuro ? 'light' : 'dark';
});

document.getElementById('btn-copy').addEventListener('click', async function(){
  const msg = document.getElementById('copy-msg');
  if(!ULT) return;
  const u = ULT;
  const texto = [
    'Simulador da Reforma Tributária — Produtor Rural (' + u.ano + ')',
    'Receita anual estimada: ' + brl(u.recAnual) + ' · ' + u.estado,
    'Regime atual (' + u.regimeTxt + '): ' + brl(u.atual * u.M) + u.U,
    'Reforma ' + u.ano + ' (' + u.aplTxt + '): ' + brl(u.tot * u.M) + u.U + ', carga de ' + pc(u.carga * 100, 1) + ' da receita',
    'Reforma 2033 (regime pleno): ' + brl(u.tot33 * u.M) + u.U,
    'Crédito gerado ao comprador: ' + brl(u.credB2B * u.M) + u.U,
    'Estimativa didática; não substitui análise tributária formal.'
  ].join('\n');
  try {
    await navigator.clipboard.writeText(texto);
    msg.textContent = 'Resumo copiado.';
  } catch(err){
    const ta = document.createElement('textarea');
    ta.value = texto; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch(e2){ ok = false; }
    ta.remove();
    msg.textContent = ok ? 'Resumo copiado.' : 'Não foi possível copiar neste ambiente. Selecione o texto manualmente.';
  }
});

renderInputs();
syncMode();
render();

})();
</script>
<script>
/* Ponte com o Streamlit: informa a altura ao componente e acompanha o tema do Streamlit. */
(function(){
  function enviar(tipo, dados){
    window.parent.postMessage(Object.assign({isStreamlitMessage: true, type: tipo}, dados || {}), '*');
  }
  function ajustarAltura(){
    enviar('streamlit:setFrameHeight', {height: Math.ceil(document.body.getBoundingClientRect().height)});
  }
  window.addEventListener('message', function(e){
    if(!e.data || e.data.type !== 'streamlit:render') return;
    var t = e.data.theme;
    if(t && (t.base === 'light' || t.base === 'dark')) document.documentElement.setAttribute('data-theme', t.base);
    ajustarAltura();
  });
  if(window.ResizeObserver) new ResizeObserver(ajustarAltura).observe(document.body);
  window.addEventListener('load', ajustarAltura);
  enviar('streamlit:componentReady', {apiVersion: 1});
  ajustarAltura();
})();
</script>
</body>
</html>
"""

# Remove o cabeçalho, o rodapé e as margens do Streamlit, para a página aparecer como na versão publicada.
st.markdown(
    """
    <style>
    header, footer, #MainMenu,
    [data-testid="stHeader"], [data-testid="stBottom"] { display: none !important; }
    .block-container, [data-testid="stMainBlockContainer"], [data-testid="stMain"] {
        padding: 0 !important;
        max-width: 100% !important;
    }
    [data-testid="stVerticalBlock"] { gap: 0 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def _pasta_do_componente() -> str:
    """Grava o HTML em uma pasta temporária, de onde o Streamlit serve o componente."""
    pasta = Path(tempfile.gettempdir()) / "simulador_reforma_produtor_rural"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "index.html").write_text(HTML_SIMULADOR, encoding="utf-8")
    return str(pasta)


try:
    simulador = components.declare_component(
        "simulador_reforma_produtor_rural",
        path=_pasta_do_componente(),
    )
    simulador(key="simulador_reforma_produtor_rural")
except Exception:
    # Plano B: se o componente não puder ser registrado, mostra o mesmo HTML direto na página.
    if hasattr(st, "iframe"):
        st.iframe(HTML_SIMULADOR)
    else:
        components.html(HTML_SIMULADOR, height=4300, scrolling=True)
