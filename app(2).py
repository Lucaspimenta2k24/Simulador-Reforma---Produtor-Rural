"""Simulador da Reforma Tributária — Produtor Rural (IBS + CBS), versão Streamlit.

É o simulador da versão futurista, com seletor de cor de fundo. O HTML fica dentro deste arquivo, então o repositório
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
<meta name="description" content="Simulador IBS + CBS para empresa produtora rural, com gado vivo, cortes e produtos agrícolas, na transição de 2026 a 2033.">
<meta name="claude:search" content="Simulador da reforma tributária (IBS e CBS) para empresa produtora rural, com gado vivo, cortes de carne e produtos agrícolas. Projeta a transição de 2026 a 2033, compara o regime atual com os enquadramentos de contribuinte e não contribuinte, e permite escolher a cor de fundo. Visual futurista, em tema escuro ou claro.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{
  box-sizing:border-box;
  padding-top:env(safe-area-inset-top,0px);
  padding-bottom:env(safe-area-inset-bottom,0px);
  --bg:#06100d;
  --ink:#e6fbf3;
  --ink-2:#8fb2a6;
  --accent:#35f0c0;
  --accent-ink:#031510;
  --accent-soft:color-mix(in srgb,var(--accent) 16%,transparent);
  --accent-glow:color-mix(in srgb,var(--accent) 46%,transparent);
  --amber:#ffb84d;
  --violet:#b8a8ff;
  --slate:#93a4b5;
  --sky:#7ccfff;
  --panel:color-mix(in srgb,var(--bg) 84%,#fff 16%);
  --panel-2:color-mix(in srgb,var(--bg) 92%,#fff 8%);
  --line:color-mix(in srgb,var(--accent) 28%,transparent);
  --line-2:color-mix(in srgb,var(--ink) 11%,transparent);
  --grid:color-mix(in srgb,var(--accent) 9%,transparent);
  --c-atual:var(--slate);
  --c-contrib:var(--accent);
  --c-nc:var(--amber);
  --c-debit:var(--sky);
  --c-credit:var(--accent);
  --c-embed:var(--amber);
  --c-net:var(--violet);
  color-scheme:dark;
}
:root[data-tom="claro"]{
  --ink:#0b1b17;
  --ink-2:#43625a;
  --accent:#07806a;
  --accent-ink:#ffffff;
  --amber:#b86a06;
  --violet:#5b3fd0;
  --slate:#5b6b78;
  --sky:#1866a8;
  --panel:color-mix(in srgb,var(--bg) 60%,#fff 40%);
  --panel-2:color-mix(in srgb,var(--bg) 76%,#fff 24%);
  --line:color-mix(in srgb,var(--accent) 34%,transparent);
  --line-2:color-mix(in srgb,var(--ink) 12%,transparent);
  --grid:color-mix(in srgb,var(--accent) 10%,transparent);
  color-scheme:light;
}
*,*::before,*::after{box-sizing:border-box}
[hidden]{display:none!important}
html{scroll-padding-top:env(safe-area-inset-top,0px)}
body{
  margin:0;min-height:100%;color:var(--ink);background-color:var(--bg);
  background-image:radial-gradient(var(--grid) 1px,transparent 1.4px);background-size:22px 22px;
  font:15px/1.55 "IBM Plex Sans",system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  -webkit-font-smoothing:antialiased;
}
button,input,select{font:inherit;color:inherit}
.wrap{position:relative;isolation:isolate;overflow-x:clip;max-width:1280px;margin:0 auto;padding:22px 16px 40px}
.wrap::before{content:"";position:absolute;z-index:-1;top:-190px;left:50%;width:min(1100px,140%);height:560px;transform:translateX(-50%);background:radial-gradient(closest-side,color-mix(in srgb,var(--accent) 17%,transparent),transparent);pointer-events:none}

/* Cabeçalho */
.topo{position:relative;display:grid;gap:14px;margin-bottom:20px}
.marca{display:flex;align-items:center;gap:14px;min-width:0}
.logo{width:46px;height:46px;flex:0 0 auto;filter:drop-shadow(0 0 10px var(--accent-glow))}
h1{margin:0;font:600 clamp(22px,3.1vw,31px)/1.1 "Chakra Petch","Rajdhani","Segoe UI",system-ui,sans-serif;letter-spacing:.01em}
.sub{margin:4px 0 0;color:var(--ink-2);font-size:14px}
.varredura{position:absolute;left:0;right:0;bottom:-12px;height:1px;overflow:hidden;pointer-events:none}
.varredura i{display:block;width:100%;height:100%;background:linear-gradient(90deg,transparent,var(--accent),transparent);transform:translateX(-100%);animation:varredura 2.4s cubic-bezier(.2,.7,.2,1) .15s 1 both}
@keyframes varredura{to{transform:translateX(100%)}}

/* Barra de ferramentas e cor de fundo */
.barra{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 18px;padding:10px 12px;border:1px solid var(--line);border-radius:16px;background:var(--panel);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}
.fundo{display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.rotulo{font:500 12px/1 "Chakra Petch",system-ui,sans-serif;letter-spacing:.1em;color:var(--ink-2)}
.swatches{display:flex;flex-wrap:wrap;gap:8px}
.sw{width:24px;height:24px;padding:0;border-radius:50%;border:1px solid color-mix(in srgb,var(--ink) 32%,transparent);background:var(--c);cursor:pointer;transition:transform .15s ease,box-shadow .2s ease}
.sw:hover{transform:scale(1.08)}
.sw[aria-pressed="true"]{box-shadow:0 0 0 2px var(--bg),0 0 0 4px var(--accent)}
#cor-picker{width:38px;height:30px;padding:0;border:1px solid var(--line);border-radius:9px;background:none;cursor:pointer}
#cor-picker::-webkit-color-swatch-wrapper{padding:3px}
#cor-picker::-webkit-color-swatch{border:0;border-radius:6px}
#cor-picker::-moz-color-swatch{border:0;border-radius:6px}
.hex{width:108px;padding:6px 9px;border:1px solid var(--line);border-radius:9px;background:var(--panel-2);font-variant-numeric:tabular-nums;letter-spacing:.05em;text-transform:uppercase}
.hex:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-soft)}
.hex.invalido{border-color:#ff6b6b;box-shadow:0 0 0 3px rgba(255,107,107,.18)}
.grupo-direita{display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.btn,.btn-sm{border:1px solid var(--line);background:var(--panel-2);border-radius:10px;padding:8px 13px;cursor:pointer;font-weight:500;transition:border-color .2s,box-shadow .2s}
.btn-sm{padding:6px 11px;font-size:13px}
.btn:hover,.btn-sm:hover{border-color:var(--accent);box-shadow:0 0 18px var(--accent-soft)}
.btn:focus-visible,.btn-sm:focus-visible,.sw:focus-visible,.seg button:focus-visible,#cor-picker:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.seg{display:inline-flex;padding:3px;border:1px solid var(--line);border-radius:999px;background:var(--panel-2)}
.seg button{border:0;background:transparent;color:var(--ink-2);padding:7px 14px;border-radius:999px;cursor:pointer;font-weight:500}
.seg button[aria-pressed="true"]{background:var(--accent);color:var(--accent-ink);box-shadow:0 0 16px var(--accent-glow)}
.copy-msg{margin:0;flex-basis:100%;min-height:1.2em;font-size:12px;color:var(--ink-2)}
.copy-msg:empty{display:none}

/* Estrutura */
.grid{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:18px;align-items:start}
aside,main{min-width:0}
@media (max-width:960px){.grid{grid-template-columns:minmax(0,1fr)}}
.grade-2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px}
@media (max-width:960px){.grade-2{grid-template-columns:minmax(0,1fr)}}

/* Cartões */
.card{position:relative;min-width:0;margin-bottom:16px;padding:18px;border:1px solid var(--line);border-radius:18px;background:var(--panel);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);box-shadow:inset 0 1px 0 color-mix(in srgb,#fff 7%,transparent)}
.card-head{display:flex;align-items:center;gap:10px;margin:0 0 2px}
.card-head h2{margin:0;font:600 17px/1.2 "Chakra Petch",system-ui,sans-serif;letter-spacing:.01em}
.n{font:600 12px/1 "Chakra Petch",system-ui,sans-serif;letter-spacing:.08em;color:var(--accent);padding:5px 8px;border:1px solid var(--line);border-radius:8px}
.hint{margin:4px 0 12px;font-size:13px;color:var(--ink-2)}
.sub-sec{display:flex;align-items:center;gap:10px;margin:18px 0 4px;font:600 12px/1 "Chakra Petch",system-ui,sans-serif;letter-spacing:.1em;color:var(--ink-2)}
.sub-sec::after{content:"";flex:1;height:1px;background:var(--line-2)}
.rot{font-size:12.5px;color:var(--ink-2)}

/* Linhas de entrada */
.linha{padding:11px 0;border-bottom:1px solid var(--line-2)}
.linha:last-of-type{border-bottom:0}
.linha .nome{display:block;font-size:14px;font-weight:500}
.linha small{display:block;margin-top:1px;font-size:12px;line-height:1.35;color:var(--ink-2)}
.ctrl{display:grid;grid-template-columns:minmax(0,118px) minmax(0,1fr) auto;gap:8px;align-items:center;margin-top:8px}
@media (max-width:520px){.ctrl{grid-template-columns:minmax(0,110px) minmax(0,1fr)}.ctrl .chk{grid-column:1/-1}}
.nt{font-size:12px;font-style:italic;color:var(--ink-2)}
input[type=number],select{width:100%;min-width:0;padding:9px 10px;border:1px solid var(--line-2);border-radius:10px;background:var(--panel-2);font-variant-numeric:tabular-nums;transition:border-color .2s,box-shadow .2s}
input[type=number]:focus,select:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-soft)}
select{appearance:none;-webkit-appearance:none;padding-right:30px;background-image:linear-gradient(45deg,transparent 50%,var(--ink-2) 50%),linear-gradient(135deg,var(--ink-2) 50%,transparent 50%);background-position:calc(100% - 16px) 53%,calc(100% - 11px) 53%;background-size:5px 5px;background-repeat:no-repeat}
.campo{display:grid;gap:6px;margin:12px 0}
.campo output{font-weight:600;font-variant-numeric:tabular-nums;color:var(--accent)}
.campo-duplo{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 12px}
@media (max-width:520px){.campo-duplo{grid-template-columns:minmax(0,1fr)}}

/* Controles deslizantes */
input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:6px;margin:12px 0 4px;border-radius:999px;outline:none;background:linear-gradient(90deg,var(--accent) var(--p,0%),var(--line-2) var(--p,0%))}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:18px;height:18px;border-radius:50%;border:2px solid var(--accent);background:var(--bg);box-shadow:0 0 12px var(--accent-glow);cursor:pointer}
input[type=range]::-moz-range-thumb{width:16px;height:16px;border-radius:50%;border:2px solid var(--accent);background:var(--bg);box-shadow:0 0 12px var(--accent-glow);cursor:pointer}
input[type=range]:focus-visible{outline:2px solid var(--accent);outline-offset:4px}

/* Interruptores e opções */
.chk{position:relative;display:inline-flex;align-items:center;gap:9px;margin:8px 0 2px;font-size:13px;color:var(--ink-2);cursor:pointer;user-select:none}
.chk input,.opt input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.trilho{position:relative;flex:0 0 auto;width:36px;height:20px;border-radius:999px;background:var(--line-2);transition:background .2s}
.trilho::after{content:"";position:absolute;top:3px;left:3px;width:14px;height:14px;border-radius:50%;background:var(--ink-2);transition:transform .2s,background .2s}
.chk input:checked+.trilho{background:var(--accent)}
.chk input:checked+.trilho::after{transform:translateX(16px);background:var(--accent-ink)}
.chk input:focus-visible+.trilho{outline:2px solid var(--accent);outline-offset:2px}
.opcoes{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.opt{position:relative;cursor:pointer}
.opt span{display:inline-block;padding:7px 13px;border:1px solid var(--line-2);border-radius:999px;background:var(--panel-2);font-size:13px;color:var(--ink-2);transition:all .2s}
.opt input:checked+span{border-color:var(--accent);background:var(--accent-soft);color:var(--ink);box-shadow:0 0 14px var(--accent-soft)}
.opt input:focus-visible+span{outline:2px solid var(--accent);outline-offset:2px}
.aviso{margin:8px 0;padding:8px 10px;border:1px solid color-mix(in srgb,var(--amber) 55%,transparent);border-radius:10px;background:color-mix(in srgb,var(--amber) 12%,transparent);font-size:13px}

/* Resultados */
.status{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 22px;margin-bottom:16px;padding:14px 16px;border:1px solid var(--line);border-radius:16px;background:linear-gradient(120deg,var(--accent-soft),transparent 70%),var(--panel)}
.st-metricas{display:flex;flex-wrap:wrap;gap:6px 26px}
.st-metricas div{display:grid;gap:2px}
.st-metricas strong{font:600 19px/1.2 "Chakra Petch",system-ui,sans-serif;font-variant-numeric:tabular-nums}
.chip{display:inline-flex;align-items:center;gap:9px;padding:7px 13px;border:1px solid var(--line);border-radius:999px;background:var(--panel-2);font-size:13px}
.chip::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--accent);box-shadow:0 0 10px var(--accent-glow);animation:pulso 2.6s ease-in-out infinite}
@keyframes pulso{50%{opacity:.35}}
.kpis{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-bottom:16px}
@media (max-width:620px){.kpis{grid-template-columns:minmax(0,1fr)}}
.kpi{position:relative;min-width:0;padding:15px 16px;overflow:hidden;border:1px solid var(--line-2);border-radius:16px;background:var(--panel)}
.kpi .t{font-size:12px;color:var(--ink-2)}
.kpi .v{margin:6px 0 2px;font:600 clamp(20px,2.4vw,27px)/1.15 "Chakra Petch",system-ui,sans-serif;font-variant-numeric:tabular-nums}
.kpi .u{font:500 13px "IBM Plex Sans",system-ui,sans-serif;color:var(--ink-2)}
.kpi .s{font-size:12px;color:var(--ink-2)}
.kpi.destaque{border-color:var(--accent);box-shadow:0 0 30px -8px var(--accent-glow)}
.kpi.destaque::before{content:"";position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,var(--accent),transparent)}
.kpi.destaque .v{color:var(--accent)}

/* Gráficos */
.chart svg{display:block;width:100%;height:auto}
.chart text{font:11px "IBM Plex Sans",system-ui,sans-serif;fill:var(--ink-2);font-variant-numeric:tabular-nums}
.legend{display:flex;flex-wrap:wrap;gap:8px 16px;margin-top:10px;font-size:12px;color:var(--ink-2)}
.legend i{display:inline-block;width:18px;height:3px;margin-right:7px;border-radius:3px;vertical-align:middle}

/* Tabela e textos */
.tablewrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}
th,td{padding:9px 6px;border-bottom:1px solid var(--line-2);text-align:right;vertical-align:top}
th:first-child,td:first-child{text-align:left}
th{font-weight:500;color:var(--ink-2)}
tr.total td{border-top:1px solid var(--accent);border-bottom:0;font-weight:600;color:var(--accent)}
.leitura p{margin:0 0 12px;padding-left:14px;border-left:2px solid var(--accent)}
.leitura p:last-child{margin-bottom:0}
.notas{font-size:13px;color:var(--ink-2)}
.notas ul{margin:0;padding-left:18px}
.notas li{margin-bottom:7px}
.notas p{margin:0 0 9px}
.notas strong{color:var(--ink)}
.rodape{margin:24px 0 0;text-align:center;font-size:12px;color:var(--ink-2)}

@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<div class="wrap">
  <header class="topo">
    <div class="marca">
      <svg class="logo" viewBox="0 0 48 48" aria-hidden="true">
        <polygon points="24,3 42,13.5 42,34.5 24,45 6,34.5 6,13.5" fill="none" stroke="var(--accent)" stroke-width="1.6"/>
        <path d="M24 14c6.5 3.2 7.6 9.6 0 18.5-7.6-8.9-6.5-15.3 0-18.5z" fill="var(--accent)"/>
        <path d="M24 33V22" stroke="var(--bg)" stroke-width="1.6" stroke-linecap="round"/>
      </svg>
      <div>
        <h1>Simulador da Reforma Tributária</h1>
        <p class="sub">Produtor rural · IBS + CBS · transição de 2026 a 2033</p>
      </div>
    </div>
    <div class="barra" role="toolbar" aria-label="Aparência e ações">
      <div class="fundo" role="group" aria-label="Cor de fundo">
        <span class="rotulo">Fundo</span>
        <div class="swatches" id="swatches"></div>
        <input type="color" id="cor-picker" value="#06100d" aria-label="Escolher a cor de fundo">
        <input type="text" class="hex" id="cor-hex" maxlength="7" spellcheck="false" autocomplete="off" value="#06100D" aria-label="Código hexadecimal da cor de fundo">
        <button type="button" class="btn-sm" id="btn-fundo-padrao">Padrão</button>
      </div>
      <div class="grupo-direita">
        <div class="seg" role="group" aria-label="Unidade de exibição">
          <button type="button" data-mode="mensal" aria-pressed="true">Mensal</button>
          <button type="button" data-mode="anual" aria-pressed="false">Anual</button>
        </div>
        <button type="button" class="btn" id="btn-copy">Copiar resumo</button>
        <button type="button" class="btn" id="btn-reset">Restaurar valores</button>
      </div>
      <p class="copy-msg" id="copy-msg" aria-live="polite"></p>
    </div>
    <span class="varredura" aria-hidden="true"><i></i></span>
  </header>

  <div class="grid">
    <aside id="inputs" aria-label="Premissas da simulação"></aside>
    <main id="results">
      <div class="status" id="status"></div>
      <div class="kpis" id="kpis"></div>

      <section class="card">
        <div class="card-head"><h2>Trajetória da transição</h2></div>
        <p class="hint">Regime atual e os dois enquadramentos no novo regime. O marcador destaca o ano selecionado.</p>
        <div class="chart" id="c-traj"></div>
        <div class="legend" id="l-traj"></div>
      </section>

      <div class="grade-2">
        <section class="card">
          <div class="card-head"><h2>Atual × ano selecionado</h2></div>
          <p class="hint">Tributo sobre consumo no ano escolhido, com o ICMS e o ISS que restarem.</p>
          <div class="chart" id="c-bar"></div>
        </section>
        <section class="card">
          <div class="card-head"><h2>Débito, crédito e líquido</h2></div>
          <p class="hint">Regime aplicado. No não contribuinte aparece o tributo embutido nas compras, que não gera crédito.</p>
          <div class="chart" id="c-deb"></div>
        </section>
      </div>

      <section class="card">
        <div class="card-head"><h2>Sensibilidade ao volume de compras tributáveis</h2></div>
        <p class="hint" id="h-sens"></p>
        <div class="chart" id="c-sens"></div>
        <div class="legend" id="l-sens"></div>
      </section>

      <section class="card">
        <div class="card-head"><h2>Demonstrativo da apuração</h2></div>
        <p class="hint" id="h-tab"></p>
        <div class="tablewrap" id="tab"></div>
      </section>

      <section class="card leitura">
        <div class="card-head"><h2>Leitura estratégica</h2></div>
        <div id="leitura"></div>
      </section>

      <section class="card notas">
        <div class="card-head"><h2>Regras do agro aplicadas</h2></div>
        <ul>
          <li><strong>Enquadramento:</strong> produtor com receita anual abaixo de R$ 3,6 milhões (corrigidos pelo IPCA) não é contribuinte do IBS e da CBS, e o produtor integrado também não é (art. 164). A opção pelo regime regular está no art. 165.</li>
          <li><strong>Produtos in natura:</strong> redução de 60% nas alíquotas de CBS e IBS. O gado vivo entra nessa regra, em princípio, quando não é industrializado.</li>
          <li><strong>Insumos agropecuários (Anexo IX):</strong> redução de 60%, incluindo rações industrializadas e registradas no MAPA.</li>
          <li><strong>Cesta básica nacional (Anexo I):</strong> alíquota zero, incluindo carnes bovinas, com o crédito das etapas anteriores mantido (art. 52).</li>
          <li><strong>Hortícolas, frutas e ovos (Anexo XV):</strong> alíquota zero.</li>
          <li><strong>Tratores, máquinas e implementos</strong> vendidos a produtor não contribuinte: alíquota zero (arts. 110 e 138).</li>
          <li><strong>Crédito presumido:</strong> o comprador do regime regular apropria crédito sobre compras de produtor não contribuinte (art. 168). O percentual é fixado todo ano por ato conjunto.</li>
        </ul>
      </section>

      <section class="card notas">
        <div class="card-head"><h2>Premissas simplificadas</h2></div>
        <p><strong>2026:</strong> ano de teste, com CBS de 0,9% e IBS de 0,1% compensados com PIS/COFINS. Neste modelo, o regime regular fica neutro.</p>
        <p><strong>2027 e 2028:</strong> PIS/COFINS extintos. A CBS usa a alíquota de referência menos 0,1 ponto percentual, e o IBS fica em 0,1%. ICMS e ISS seguem integrais.</p>
        <p><strong>2029 a 2032:</strong> ICMS e ISS caem 10 pontos por ano, e o modelo faz o IBS crescer na mesma proporção. <strong>2033:</strong> regime pleno.</p>
        <p><strong>Alíquotas:</strong> o TCU calculou CBS de 11,3% para 2027, e o Senado precisa fixar a alíquota por resolução até 15/12/2026. O IBS de referência ainda não foi fixado: 15,2% é um cenário que respeita o teto combinado de 26,5%.</p>
        <p><strong>Créditos e débitos</strong> são apurados no mesmo mês. Saldo credor aparece como valor negativo, sem fluxo de caixa.</p>
        <p><strong>Não modelados:</strong> suspensões de PIS/COFINS (Lei 10.925/2004), regime próprio de combustíveis, Imposto Seletivo, substituição tributária, benefícios estaduais, contribuições previdenciárias (FUNRURAL/INSS), IRPJ e CSLL.</p>
        <p>Ferramenta de apoio e estimativa didática. Não substitui análise do contador nem parecer tributário.</p>
      </section>
    </main>
  </div>
  <p class="rodape">Estimativa didática · não substitui análise do contador nem parecer tributário</p>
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

function linhaReceita(r, i){
  return '<div class="linha">' +
    '<span class="nome">' + esc(r.nome) + '</span>' + (r.nota ? '<small>' + esc(r.nota) + '</small>' : '') +
    '<div class="ctrl">' +
      '<input type="number" min="0" step="1000" inputmode="decimal" value="' + r.valor + '" aria-label="' + esc(r.nome) + ': valor mensal" data-k="r" data-i="' + i + '" data-f="valor">' +
      '<select aria-label="' + esc(r.nome) + ': tratamento" data-k="r" data-i="' + i + '" data-f="b">' + opts(r.b, OPC) + '</select>' +
    '</div></div>';
}

function linhaCompra(c, i){
  const trat = c.trib
    ? '<select aria-label="' + esc(c.nome) + ': tratamento" data-k="c" data-i="' + i + '" data-f="b">' + opts(c.b, OPC) + '</select>' +
      '<label class="chk"><input type="checkbox" data-k="c" data-i="' + i + '" data-f="cred"' + (c.cred ? ' checked' : '') + '><span class="trilho" aria-hidden="true"></span><span>crédito</span></label>'
    : '<span class="nt">não tributado</span>';
  return '<div class="linha">' +
    '<span class="nome">' + esc(c.nome) + '</span>' + (c.nota ? '<small>' + esc(c.nota) + '</small>' : '') +
    '<div class="ctrl">' +
      '<input type="number" min="0" step="500" inputmode="decimal" value="' + c.valor + '" aria-label="' + esc(c.nome) + ': valor mensal" data-k="c" data-i="' + i + '" data-f="valor">' +
      trat +
    '</div></div>';
}

function renderInputs(){
  const P = S.p;
  const anosOpc = ANOS.map(function(a){
    return '<option value="' + a + '"' + (P.ano === a ? ' selected' : '') + '>' + a + (a === 2026 ? ' (teste)' : '') + '</option>';
  }).join('');
  const enqOpc = [['auto', 'Automático pela receita'], ['contrib', 'Contribuinte por opção'], ['nc', 'Não contribuinte']].map(function(o){
    return '<label class="opt"><input type="radio" name="enq" value="' + o[0] + '" data-k="p" data-f="enq"' + (P.enq === o[0] ? ' checked' : '') + '><span>' + o[1] + '</span></label>';
  }).join('');

  document.getElementById('inputs').innerHTML =
    '<section class="card">' +
      '<div class="card-head"><span class="n">01</span><h2>Perfil da empresa</h2></div>' +
      '<p class="hint">Médias mensais em R$. O limite de enquadramento é comparado com a receita anual (mensal × 12).</p>' +
      '<div class="sub-sec">Receitas</div>' + S.receitas.map(linhaReceita).join('') +
      '<div class="sub-sec">Compras e custos</div>' + S.compras.map(linhaCompra).join('') +
      '<div class="campo"><span class="rot">Compras sem nota fiscal (produtor pessoa física), sem crédito <output data-out="semNota"></output></span>' +
        '<input type="range" min="0" max="100" step="1" value="' + P.semNota + '" data-k="p" data-f="semNota"></div>' +
      '<div class="campo"><span class="rot">Vendas para empresas (B2B) <output data-out="b2b"></output></span>' +
        '<input type="range" min="0" max="100" step="1" value="' + P.b2b + '" data-k="p" data-f="b2b"></div>' +
      '<label class="chk"><input type="checkbox" data-k="p" data-f="integrado"' + (P.integrado ? ' checked' : '') + '><span class="trilho" aria-hidden="true"></span><span>Produtor integrado (contrato com agroindústria)</span></label>' +
    '</section>' +
    '<section class="card">' +
      '<div class="card-head"><span class="n">02</span><h2>Regime atual</h2></div>' +
      '<p class="hint">Empresa tributada pelo lucro presumido ou pelo lucro real. Ajuste as alíquotas ao que a empresa recolhe hoje.</p>' +
      '<div class="campo"><span class="rot">Regime</span><select data-k="p" data-f="regime">' +
        '<option value="presumido"' + (P.regime === 'presumido' ? ' selected' : '') + '>Lucro Presumido (PIS/COFINS cumulativo)</option>' +
        '<option value="real"' + (P.regime === 'real' ? ' selected' : '') + '>Lucro Real (PIS/COFINS não cumulativo)</option>' +
      '</select></div>' +
      '<div class="campo-duplo">' +
        '<div class="campo"><span class="rot">PIS/COFINS sobre vendas (%)</span><input type="number" step="0.01" id="pis" value="' + P.pis + '" data-k="p" data-f="pis"></div>' +
        '<div class="campo"><span class="rot">Crédito de PIS/COFINS sobre compras (%)</span><input type="number" step="0.01" id="pisCred" value="' + P.pisCred + '" data-k="p" data-f="pisCred"></div>' +
        '<div class="campo"><span class="rot">ICMS efetivo sobre vendas (%)</span><input type="number" step="0.01" value="' + P.icms + '" data-k="p" data-f="icms"></div>' +
        '<div class="campo"><span class="rot">Crédito de ICMS sobre compras (%)</span><input type="number" step="0.01" value="' + P.icmsCred + '" data-k="p" data-f="icmsCred"></div>' +
      '</div>' +
      '<p class="hint">O ICMS varia por estado e produto, e muitas vendas agropecuárias têm diferimento. Suspensões de PIS/COFINS não são aplicadas automaticamente.</p>' +
    '</section>' +
    '<section class="card">' +
      '<div class="card-head"><span class="n">03</span><h2>Novo regime · IBS + CBS</h2></div>' +
      '<p class="hint">Alíquotas de referência, enquadramento e crédito presumido.</p>' +
      '<div class="campo-duplo">' +
        '<div class="campo"><span class="rot">Ano de referência</span><select data-k="p" data-f="ano">' + anosOpc + '</select></div>' +
        '<div class="campo"><span class="rot">Limite de enquadramento (R$/ano)</span><input type="number" step="10000" value="' + P.limite + '" data-k="p" data-f="limite"></div>' +
        '<div class="campo"><span class="rot">CBS de referência (%)</span><input type="number" step="0.1" value="' + P.cbs + '" data-k="p" data-f="cbs"></div>' +
        '<div class="campo"><span class="rot">IBS de referência (%)</span><input type="number" step="0.1" value="' + P.ibs + '" data-k="p" data-f="ibs"></div>' +
      '</div>' +
      '<div class="aviso" id="warn-teto" hidden></div>' +
      '<div class="campo"><span class="rot">Enquadramento</span><div class="opcoes">' + enqOpc + '</div></div>' +
      '<div class="campo"><span class="rot">Crédito presumido do comprador (%), a ser publicado para cada ano</span><input type="number" step="0.1" min="0" value="' + P.pres + '" data-k="p" data-f="pres"></div>' +
    '</section>';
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

function syncModo(){
  document.querySelectorAll('[data-mode]').forEach(function(b){
    b.setAttribute('aria-pressed', String(b.dataset.mode === S.p.mode));
  });
}

function atualizaSliders(){
  document.querySelectorAll('input[type=range]').forEach(function(el){
    const max = Number(el.max) || 100;
    el.style.setProperty('--p', (Number(el.value) / max * 100) + '%');
  });
}

function legenda(){
  return [['var(--c-atual)', 'Regime atual'], ['var(--c-contrib)', 'Contribuinte'], ['var(--c-nc)', 'Não contribuinte']]
    .map(function(x){ return '<span><i style="background:' + x[0] + '"></i>' + x[1] + '</span>'; }).join('');
}

/* ----- Gráficos em SVG ----- */
let UID = 0;

function larguraDoGrafico(el){
  const w = el.clientWidth || (el.parentElement ? el.parentElement.clientWidth : 0) || 640;
  return Math.max(300, Math.min(900, Math.round(w)));
}

function filtroBrilho(id, W, H){
  return '<filter id="' + id + '-glow" filterUnits="userSpaceOnUse" x="0" y="0" width="' + W + '" height="' + H + '">' +
    '<feGaussianBlur stdDeviation="2.6" result="halo"/><feMerge><feMergeNode in="halo"/><feMergeNode in="SourceGraphic"/></feMerge></filter>';
}

function lineChart(el, o){
  const id = 'lc' + (++UID);
  const W = larguraDoGrafico(el), H = Math.round(Math.max(220, Math.min(340, W * 0.5)));
  const L = Math.round(Math.min(92, Math.max(64, W * 0.135))), RM = 18, T = 24, B = 40;
  const xs = o.xs;
  const xmin = Math.min.apply(null, xs), xmax = Math.max.apply(null, xs);
  let vals = [];
  o.series.forEach(function(s){ vals = vals.concat(s.values); });
  let ymin = Math.min(0, Math.min.apply(null, vals)), ymax = Math.max(0, Math.max.apply(null, vals));
  if(ymax - ymin < 1e-6) ymax = ymin + 1;
  const pad = (ymax - ymin) * 0.08; ymin -= pad; ymax += pad;
  const X = function(x){ return L + (xmax === xmin ? 0 : (x - xmin) / (xmax - xmin) * (W - L - RM)); };
  const Y = function(y){ return T + (ymax - y) / (ymax - ymin) * (H - T - B); };

  let g = '<defs>' + filtroBrilho(id, W, H);
  o.series.forEach(function(s, si){
    if(s.area){
      g += '<linearGradient id="' + id + '-a' + si + '" x1="0" y1="0" x2="0" y2="1">' +
        '<stop offset="0" style="stop-color:' + s.color + ';stop-opacity:.30"/>' +
        '<stop offset="1" style="stop-color:' + s.color + ';stop-opacity:0"/></linearGradient>';
    }
  });
  g += '</defs>';

  for(let i = 0; i <= 4; i++){
    const v = ymin + (ymax - ymin) * i / 4;
    const yy = Y(v).toFixed(1);
    g += '<line x1="' + L + '" x2="' + (W - RM) + '" y1="' + yy + '" y2="' + yy + '" style="stroke:var(--line-2)"/>';
    g += '<text x="' + (L - 10) + '" y="' + (Y(v) + 4).toFixed(1) + '" text-anchor="end">' + esc(o.yFmt(v)) + '</text>';
  }
  const y0 = Y(0).toFixed(1);
  g += '<line x1="' + L + '" x2="' + (W - RM) + '" y1="' + y0 + '" y2="' + y0 + '" style="stroke:var(--ink-2);stroke-opacity:.45"/>';
  (o.ticks || xs).forEach(function(t){
    const xt = X(t);
    const ancora = xt > W - RM - 34 ? 'end' : (xt < L + 34 ? 'start' : 'middle');
    g += '<text x="' + xt.toFixed(1) + '" y="' + (H - 12) + '" text-anchor="' + ancora + '">' + esc((o.tickFmt || String)(t)) + '</text>';
  });
  if(o.marker !== null && o.marker !== undefined && o.marker >= xmin && o.marker <= xmax){
    const mx = X(o.marker).toFixed(1);
    g += '<line x1="' + mx + '" x2="' + mx + '" y1="' + T + '" y2="' + (H - B) + '" style="stroke:var(--accent);stroke-opacity:.6;stroke-dasharray:3 4"/>';
    if(o.markerLabel) g += '<text x="' + (parseFloat(mx) + 7).toFixed(1) + '" y="' + (T + 11) + '" style="fill:var(--ink);font-weight:600">' + esc(o.markerLabel) + '</text>';
  }
  o.series.forEach(function(s, si){
    const pts = s.values.map(function(v, i){ return [X(xs[i]), Y(v)]; });
    const d = pts.map(function(p, i){ return (i ? 'L' : 'M') + p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' ');
    if(s.area && pts.length){
      const base = Y(0).toFixed(1);
      g += '<path d="' + d + ' L' + pts[pts.length - 1][0].toFixed(1) + ',' + base + ' L' + pts[0][0].toFixed(1) + ',' + base + ' Z" style="fill:url(#' + id + '-a' + si + ')"/>';
    }
    g += '<path d="' + d + '" fill="none" stroke-linejoin="round" stroke-linecap="round" style="stroke:' + s.color + ';stroke-width:' + (s.width || 2.6) + ';' +
      (s.dash ? 'stroke-dasharray:6 5;' : '') + (s.glow ? 'filter:url(#' + id + '-glow);' : '') + '"/>';
    if(s.dots && o.marker !== null && o.marker !== undefined){
      const idx = xs.indexOf(o.marker);
      if(idx >= 0) g += '<circle cx="' + pts[idx][0].toFixed(1) + '" cy="' + pts[idx][1].toFixed(1) + '" r="4.5" style="fill:' + s.color + ';stroke:var(--bg);stroke-width:2"/>';
    }
  });
  el.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Gráfico de linhas">' + g + '</svg>';
}

function barChart(el, o){
  const id = 'bc' + (++UID);
  const W = larguraDoGrafico(el), H = Math.round(Math.max(230, Math.min(300, W * 0.72)));
  const L = Math.round(Math.min(92, Math.max(64, W * 0.135))), RM = 14, T = 30, B = 40;
  const vals = o.values;
  let ymin = Math.min(0, Math.min.apply(null, vals)), ymax = Math.max(0, Math.max.apply(null, vals));
  if(ymax - ymin < 1e-6) ymax = ymin + 1;
  const pad = (ymax - ymin) * 0.16; ymin -= pad; ymax += pad;
  const Y = function(y){ return T + (ymax - y) / (ymax - ymin) * (H - T - B); };
  const n = vals.length, slot = (W - L - RM) / n, bw = Math.min(92, slot * 0.56);

  let g = '<defs>' + filtroBrilho(id, W, H);
  vals.forEach(function(v, i){
    g += '<linearGradient id="' + id + '-g' + i + '" x1="0" y1="0" x2="0" y2="1">' +
      '<stop offset="0" style="stop-color:' + o.colors[i] + ';stop-opacity:1"/>' +
      '<stop offset="1" style="stop-color:' + o.colors[i] + ';stop-opacity:.22"/></linearGradient>';
  });
  g += '</defs>';

  for(let i = 0; i <= 4; i++){
    const v = ymin + (ymax - ymin) * i / 4;
    const yy = Y(v).toFixed(1);
    g += '<line x1="' + L + '" x2="' + (W - RM) + '" y1="' + yy + '" y2="' + yy + '" style="stroke:var(--line-2)"/>';
    g += '<text x="' + (L - 10) + '" y="' + (Y(v) + 4).toFixed(1) + '" text-anchor="end">' + esc(o.yFmt(v)) + '</text>';
  }
  const y0 = Y(0);
  g += '<line x1="' + L + '" x2="' + (W - RM) + '" y1="' + y0.toFixed(1) + '" y2="' + y0.toFixed(1) + '" style="stroke:var(--ink-2);stroke-opacity:.45"/>';
  vals.forEach(function(v, i){
    const cx = L + slot * i + slot / 2;
    const yv = Y(v);
    const top = Math.min(yv, y0), h = Math.max(2, Math.abs(yv - y0));
    g += '<rect x="' + (cx - bw / 2).toFixed(1) + '" y="' + top.toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + h.toFixed(1) +
      '" rx="8" style="fill:url(#' + id + '-g' + i + ');filter:url(#' + id + '-glow)"/>';
    const ly = v >= 0 ? top - 8 : top + h + 16;
    g += '<text x="' + cx.toFixed(1) + '" y="' + ly.toFixed(1) + '" text-anchor="middle" style="fill:var(--ink);font-weight:600;font-size:12px">' + esc(o.vFmt(v)) + '</text>';
    g += '<text x="' + cx.toFixed(1) + '" y="' + (H - 12) + '" text-anchor="middle">' + esc(o.labels[i]) + '</text>';
  });
  el.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Gráfico de barras">' + g + '</svg>';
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


/* ----- Cor de fundo ----- */
const FUNDOS = [
  {nome:'Noite verde', cor:'#06100d'},
  {nome:'Grafite', cor:'#15191e'},
  {nome:'Oceano', cor:'#061d2c'},
  {nome:'Ametista', cor:'#1b1230'},
  {nome:'Névoa', cor:'#e6efec'},
  {nome:'Areia', cor:'#f2eadb'}
];
const FUNDO_PADRAO = '#06100d';
const CHAVE_FUNDO = 'simulador-reforma:fundo';

function hexValido(v){
  const m = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(String(v || '').trim());
  if(!m) return null;
  let h = m[1].toLowerCase();
  if(h.length === 3) h = h.split('').map(function(c){ return c + c; }).join('');
  return '#' + h;
}

function luminancia(hex){
  const n = parseInt(hex.slice(1), 16);
  const canal = function(c){ c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
  return 0.2126 * canal((n >> 16) & 255) + 0.7152 * canal((n >> 8) & 255) + 0.0722 * canal(n & 255);
}

function lerFundoSalvo(){
  try { return hexValido(localStorage.getItem(CHAVE_FUNDO)); } catch(e){ return null; }
}

function gravarFundo(hex){
  try { localStorage.setItem(CHAVE_FUNDO, hex); } catch(e){}
}

function aplicaFundo(hex, persistir){
  const root = document.documentElement;
  root.style.setProperty('--bg', hex);
  root.dataset.tom = luminancia(hex) > 0.18 ? 'claro' : 'escuro';
  document.getElementById('cor-picker').value = hex;
  const txt = document.getElementById('cor-hex');
  if(document.activeElement !== txt) txt.value = hex.toUpperCase();
  txt.classList.remove('invalido');
  document.querySelectorAll('.sw').forEach(function(b){
    b.setAttribute('aria-pressed', String(b.dataset.cor === hex));
  });
  if(persistir) gravarFundo(hex);
}

function renderSwatches(){
  document.getElementById('swatches').innerHTML = FUNDOS.map(function(f){
    return '<button type="button" class="sw" data-cor="' + f.cor + '" style="--c:' + f.cor + '" title="' + esc(f.nome) +
      '" aria-label="Fundo ' + esc(f.nome) + '" aria-pressed="false"></button>';
  }).join('');
}

/* ----- Resultados ----- */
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
  atualizaSliders();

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
    '<div class="st-metricas">' +
      '<div><span class="rot">Receita anual estimada</span><strong>' + brl(recAnual) + '</strong></div>' +
      '<div><span class="rot">Limite de enquadramento</span><strong>' + brl(P.limite) + '</strong></div>' +
    '</div>' +
    '<span class="chip">' + esc(estado) + '</span>';

  const efeito = Math.abs(dif) < 1 ? 'Sem diferença' : ((dif < 0 ? 'Economia' : 'Custo a mais') + ' de ' + brl(Math.abs(dif)) + U);
  const kp = [
    {t:'Regime atual', v:r.atual * M, s:(P.regime === 'real' ? 'Lucro Real' : 'Lucro Presumido') + ' · PIS/COFINS de ' + pc(P.pis) + ' sobre vendas', d:false},
    {t:'Reforma em ' + P.ano + ' · ' + (contrib ? 'contribuinte' : 'não contribuinte'), v:tot * M, s:efeito + ' · carga de ' + pc(carga * 100, 1), d:true},
    {t:'Reforma em 2033 (regime pleno)', v:tot33 * M, s:'IBS e CBS integrais, ICMS e ISS extintos', d:false},
    {t:'Crédito gerado ao comprador', v:credB2B * M, s:contrib ? ('CBS e IBS destacados · ' + pc(P.b2b, 0) + ' das vendas são B2B') : ('Crédito presumido de ' + pc(P.pres) + ' sobre ' + pc(P.b2b, 0) + ' das vendas'), d:false}
  ];
  document.getElementById('kpis').innerHTML = kp.map(function(k){
    return '<div class="kpi' + (k.d ? ' destaque' : '') + '"><div class="t">' + esc(k.t) + '</div>' +
      '<div class="v">' + brl(k.v) + ' <span class="u">' + U + '</span></div><div class="s">' + esc(k.s) + '</div></div>';
  }).join('');

  const serie = ANOS.map(function(y){ return totais(P, b, y); });
  lineChart(document.getElementById('c-traj'), {
    xs: ANOS, ticks: ANOS, tickFmt: String,
    series: [
      {color:'var(--c-atual)', values: serie.map(function(t){ return t.atual * M; }), dash:true, width:2},
      {color:'var(--c-contrib)', values: serie.map(function(t){ return t.totC * M; }), glow:true, area:true, dots:true},
      {color:'var(--c-nc)', values: serie.map(function(t){ return t.totNC * M; }), glow:true, dots:true}
    ],
    yFmt: mil, marker: P.ano, markerLabel: String(P.ano)
  });
  document.getElementById('l-traj').innerHTML = legenda();

  barChart(document.getElementById('c-bar'), {
    labels: ['Atual', 'Contrib.', 'Não contrib.'],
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
      {color:'var(--c-atual)', values: pts.map(function(q){ return q.atual * M; }), dash:true, width:2},
      {color:'var(--c-contrib)', values: pts.map(function(q){ return q.c * M; }), glow:true},
      {color:'var(--c-nc)', values: pts.map(function(q){ return q.nc * M; }), glow:true}
    ],
    yFmt: mil,
    marker: marca,
    markerLabel: marca !== null ? 'equilíbrio ' + mil(marca) : ''
  });
  document.getElementById('l-sens').innerHTML = legenda();
  document.getElementById('h-sens').textContent = 'Eixo horizontal: compras tributáveis com nota, de zero até ' + mil(rango * M) + U +
    '. As curvas se cruzam no ponto de equilíbrio entre os regimes contribuinte e não contribuinte.';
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

/* ----- Eventos ----- */
const caixaEntradas = document.getElementById('inputs');
caixaEntradas.addEventListener('input', onField);
caixaEntradas.addEventListener('change', onField);

document.querySelectorAll('[data-mode]').forEach(function(btn){
  btn.addEventListener('click', function(){
    S.p.mode = btn.dataset.mode;
    syncModo();
    render();
  });
});

document.getElementById('btn-reset').addEventListener('click', function(){
  S = defaults();
  renderInputs();
  syncModo();
  render();
});

document.getElementById('swatches').addEventListener('click', function(e){
  const b = e.target.closest('.sw');
  if(b) aplicaFundo(b.dataset.cor, true);
});

document.getElementById('cor-picker').addEventListener('input', function(e){
  aplicaFundo(e.target.value, true);
});

const campoHex = document.getElementById('cor-hex');
campoHex.addEventListener('input', function(){
  const h = hexValido(campoHex.value);
  if(h) aplicaFundo(h, true);
  else campoHex.classList.add('invalido');
});
campoHex.addEventListener('blur', function(){
  const atual = document.documentElement.style.getPropertyValue('--bg').trim() || FUNDO_PADRAO;
  campoHex.value = atual.toUpperCase();
  campoHex.classList.remove('invalido');
});

document.getElementById('btn-fundo-padrao').addEventListener('click', function(){
  aplicaFundo(FUNDO_PADRAO, false);
  try { localStorage.removeItem(CHAVE_FUNDO); } catch(e){}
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

/* ----- Inicialização ----- */
let larguraUltima = 0, rTimer = null;
if(window.ResizeObserver){
  new ResizeObserver(function(entradas){
    const w = Math.round(entradas[0].contentRect.width);
    if(w !== larguraUltima){
      larguraUltima = w;
      clearTimeout(rTimer);
      rTimer = setTimeout(render, 120);
    }
  }).observe(document.getElementById('results'));
}

renderSwatches();
aplicaFundo(lerFundoSalvo() || FUNDO_PADRAO, false);
renderInputs();
syncModo();
render();

})();
</script>
<script>
/* Ponte com o Streamlit: informa a altura do conteúdo, para o componente não ter rolagem interna. */
(function(){
  function enviar(tipo, dados){
    window.parent.postMessage(Object.assign({isStreamlitMessage: true, type: tipo}, dados || {}), '*');
  }
  function ajustarAltura(){
    enviar('streamlit:setFrameHeight', {height: Math.ceil(document.body.getBoundingClientRect().height)});
  }
  window.addEventListener('message', function(e){
    if(e.data && e.data.type === 'streamlit:render') ajustarAltura();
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
