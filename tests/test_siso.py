"""Testes de regressão do SISO Designer.

Rodam a página index.html num Chromium sem janela (Playwright) e conferem
números conhecidos, interações e a exportação de PDF.

Uso:
    pip install pytest playwright
    playwright install chromium
    pytest tests -v

Para usar um Chrome já instalado em vez do Chromium do Playwright:
    CHROME_PATH=/caminho/do/chrome pytest tests -v
"""
import os
import re
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

PAGE = (Path(__file__).resolve().parents[1] / "index.html").as_uri()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        kw = {"args": ["--no-sandbox"]}
        if os.environ.get("CHROME_PATH"):
            kw["executable_path"] = os.environ["CHROME_PATH"]
        b = p.chromium.launch(**kw)
        yield b
        b.close()


def open_page(browser, width=1500, height=900):
    ctx = browser.new_context(viewport={"width": width, "height": height}, accept_downloads=True)
    pg = ctx.new_page()
    pg.errors = []
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    # fontes externas não são necessárias para os testes
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
    pg.route("**/fonts.gstatic.com/**", lambda r: r.abort())
    pg.goto(PAGE)
    pg.wait_for_timeout(1000)
    return pg


@pytest.fixture
def page(browser):
    pg = open_page(browser)
    yield pg
    assert pg.errors == [], f"erros de JavaScript: {pg.errors}"
    pg.context.close()


def num(text, pattern):
    m = re.search(pattern, text)
    assert m, f"padrão {pattern!r} não encontrado em {text!r}"
    return float(m.group(1))


def set_plant(pg, expr):
    pg.fill("#inG", expr)
    pg.press("#inG", "Enter")
    pg.wait_for_timeout(500)


# ---------------------------------------------------------------- numéricos

def test_margens_planta_classica(page):
    """1/(s(s+1)(s+5)), K = 1: MG = 20·log10(30) dB em √5 rad/s."""
    info = page.inner_text("#bInfo")
    assert num(info, r"MG ([\d.]+) dB") == pytest.approx(29.54, abs=0.05)
    assert num(info, r"MG [\d.]+ dB @ ([\d.]+)") == pytest.approx(5 ** 0.5, abs=0.01)
    assert num(info, r"MF ([\d.]+)°") == pytest.approx(76.7, abs=0.2)
    assert "estável" in page.inner_text("#bFoot")


def test_degrau_planta_classica(page):
    info = page.inner_text("#stepInfo")
    assert num(info, r"Sobressinal ([\d.]+) %") == pytest.approx(0, abs=0.05)
    assert num(info, r"tr ([\d.]+) s") == pytest.approx(8.33, rel=0.02)
    assert num(info, r"y∞ ([\d.]+)") == pytest.approx(1, abs=1e-3)


@pytest.mark.parametrize("expr, shown", [
    ("24/(1e-8*s^2+1e-5*s+1)", "(2.400e9) / (s² + 1000s + 1.000e8)"),
    ("(-s+1)/((s+1)*(s+2)*(s+3))", "(− s + 1) / (s³ + 6s² + 11s + 6)"),
    ("1/s^2", "(1) / (s²)"),
    ("tf([1 2],[1 3 2])", "(s + 2) / (s² + 3s + 2)"),
    ("zpk([-1+2i -1-2i],[0 -3],2)", "(2s² + 4s + 10) / (s² + 3s)"),
])
def test_parser_de_planta(page, expr, shown):
    set_plant(page, expr)
    assert page.inner_text("#err") == ""
    assert page.inner_text("#shG") == shown


def test_parser_erro(page):
    set_plant(page, "1/(s+")
    assert page.inner_text("#err") != ""


def test_ganho_critico_no_limite_de_estabilidade(page):
    page.fill("#inK", "30.5")
    page.press("#inK", "Enter")
    page.wait_for_timeout(400)
    assert "instável" in page.inner_text("#bFoot")
    page.fill("#inK", "29.5")
    page.press("#inK", "Enter")
    page.wait_for_timeout(400)
    assert "estável" in page.inner_text("#bFoot") and "instável" not in page.inner_text("#bFoot")


# ---------------------------------------------------------------- PID

def fill_pid(pg, values):
    for k, v in values.items():
        sel = f'[data-pk="{k}"]'
        pg.fill(sel, v)
        pg.press(sel, "Tab")
        pg.wait_for_timeout(200)


def test_pid_paralelo_ida_e_volta(page):
    page.click('[data-cv="pid"]')
    fill_pid(page, {"Kp": "2", "Ki": "0.5", "Kd": "1", "Tf": "0.05"})
    cexp = page.inner_text("#cexp")
    # numerador (Kp·Tf+Kd)s² + (Kp+Ki·Tf)s + Ki, denominador Tf·s² + s  →  K = 1.1/0.05 = 22
    assert cexp.startswith("C(s) = 22 ×")
    assert "(s + 1.547) (s + 0.2938) / s (s + 20)" in cexp
    vals = [page.input_value(f'[data-pk="{k}"]') for k in ["Kp", "Ki", "Kd", "Tf"]]
    assert vals == ["2", "0.5", "1", "0.05"]


def test_pid_forma_padrao(page):
    page.click('[data-cv="pid"]')
    fill_pid(page, {"Kp": "2", "Ki": "0.5", "Kd": "1", "Tf": "0.05"})
    page.select_option("#pidForm", "std")
    page.wait_for_timeout(200)
    vals = [page.input_value(f'[data-pk="{k}"]') for k in ["Kp", "Ti", "Td", "N"]]
    assert vals == ["2", "4", "0.5", "10"]  # Ti = Kp/Ki, Td = Kd/Kp, N = Td/Tf


def test_lead_vira_pd_com_filtro(page):
    page.click('[data-cv="pid"]')
    page.click('[data-cv="zpk"]')
    page.select_option("#addSel", "lead")
    page.click("#addBtn")
    page.wait_for_timeout(300)
    assert "PID:" in page.inner_text("#cexp") and "Tf" in page.inner_text("#cexp")


def test_sintonia_pi_atinge_margem_de_fase(page):
    page.click("#bPid")
    page.select_option("#pdT", "PI")
    page.fill("#pdW", "0.3")
    page.fill("#pdM", "60")
    page.click("#pdOk")
    page.wait_for_timeout(700)
    info = page.inner_text("#bInfo")
    assert num(info, r"MF ([\d.]+)°") == pytest.approx(60, abs=0.5)
    assert num(info, r"MF [\d.]+° @ ([\d.]+)") == pytest.approx(0.3, abs=0.01)
    assert not page.locator("#cvPid").is_hidden()


def test_exportacao_matlab_inclui_pid(page):
    page.click('[data-cv="pid"]')
    fill_pid(page, {"Kp": "2", "Ki": "0.5"})
    page.click("#bExp")
    txt = page.input_value("#expTxt")
    assert "C = zpk(" in txt and "sisotool(G, C, H, F)" in txt
    assert "C_pid = pid(2, 0.5, 0, 0)" in txt
    assert "C_std = pidstd(2, 4, 0, Inf)" in txt


# ---------------------------------------------------------------- interação

def magenta_points(pg):
    return pg.evaluate("""()=>{const c=document.querySelector('#pRL canvas'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,
      r=c.getBoundingClientRect(),s=c.width/r.width,o=[];
      for(let j=0;j<c.height;j+=2)for(let i=0;i<c.width;i+=2){const k=(j*c.width+i)*4;
        if(d[k]>180&&d[k+1]<60&&d[k+2]>100&&d[k+2]<160)o.push([r.left+i/s,r.top+j/s]);}return o;}""")


def test_arrastar_polo_de_malha_fechada_muda_ganho(page):
    pts = magenta_points(page)
    assert pts, "nenhum polo de malha fechada desenhado"
    x, y = max(pts, key=lambda q: q[0])  # polo mais à direita
    x, y = x - 3, y + 3
    page.mouse.move(x, y)
    page.mouse.down()
    for k in range(10):
        page.mouse.move(x + k, y - 12 * k)
        page.wait_for_timeout(30)
    page.mouse.up()
    page.wait_for_timeout(400)
    k = num(page.inner_text("#rlInfo"), r"K = ([\d.e+-]+)")
    assert 5 < k < 30  # subiu pelo ramo complexo, ainda estável (K crítico = 30)


def test_menu_de_contexto_e_desfazer(page):
    box = page.locator("#pRL canvas").bounding_box()
    page.mouse.click(box["x"] + box["width"] * 0.55, box["y"] + box["height"] * 0.5, button="right")
    page.click('#ctx button:has-text("Avanço")')
    page.wait_for_timeout(400)
    assert page.inner_text("#cexp").startswith("C(s) = 1 × (s +")
    page.click("#undo")
    page.wait_for_timeout(300)
    assert page.inner_text("#cexp").startswith("C(s) = 1\n") or page.inner_text("#cexp").strip().startswith("C(s) = 1\nPID")


def test_zoom_nao_se_perde_ao_mudar_ganho(page):
    box = page.locator("#pRL canvas").bounding_box()
    page.mouse.move(box["x"] + box["width"] * 0.6, box["y"] + box["height"] * 0.5)
    page.mouse.wheel(0, -300)
    page.wait_for_timeout(300)
    assert not page.eval_on_selector("#tRL [data-auto]", "e=>e.classList.contains('on')")
    page.fill("#inK", "3")
    page.press("#inK", "Enter")
    page.wait_for_timeout(400)
    assert not page.eval_on_selector("#tRL [data-auto]", "e=>e.classList.contains('on')")
    page.click("#bAuto")
    page.wait_for_timeout(200)
    assert all(page.eval_on_selector_all("[data-auto]", "es=>es.map(e=>e.classList.contains('on'))"))


def test_eixos_manuais(page):
    page.click("#tStep [data-axes]")
    page.fill('[data-a="x00"]', "0")
    page.fill('[data-a="x01"]', "10")
    page.click("#axOk")
    page.wait_for_timeout(200)
    assert not page.eval_on_selector("#tStep [data-auto]", "e=>e.classList.contains('on')")


@pytest.mark.parametrize("width,height", [(1500, 900), (1100, 800), (760, 900)])
def test_layout_grafico_de_degrau_nao_esmaga(browser, width, height):
    """Regressão: cabeçalho quebrando em várias linhas e rodapé escondido."""
    pg = open_page(browser, width, height)
    h = pg.eval_on_selector("#pStep", "e=>e.clientHeight")
    tile = pg.eval_on_selector("#tStep", "e=>e.getBoundingClientRect().height")
    head = pg.eval_on_selector("#tStep header", "e=>e.getBoundingClientRect().height")
    foot = pg.eval_on_selector("#stepInfo", "e=>{const r=e.getBoundingClientRect(),s=document.querySelector('#status').getBoundingClientRect();return r.bottom<=s.top+1||getComputedStyle(document.querySelector('#status')).position==='sticky'}")
    assert h >= 0.55 * tile, f"gráfico com {h}px num painel de {tile}px"
    assert head < 50, f"cabeçalho com {head}px (quebrou em várias linhas)"
    assert foot, "rodapé do degrau escondido atrás da barra de status"
    assert pg.errors == []
    pg.context.close()


# ---------------------------------------------------------------- PDF

def pdf_ok(data: bytes):
    assert data.startswith(b"%PDF-1.4")
    assert data.rstrip().endswith(b"%%EOF")
    xref = int(re.search(rb"startxref\n(\d+)", data).group(1))
    assert data[xref:xref + 4] == b"xref"
    # cada offset da tabela xref aponta para o início do objeto correspondente
    table = re.findall(rb"(\d{10}) 00000 n", data[xref:])
    for i, off in enumerate(table, start=1):
        assert data[int(off):].startswith(f"{i} 0 obj".encode())
    m = re.search(rb"/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]", data)
    return float(m.group(1)), float(m.group(2))


@pytest.mark.parametrize("tile", ["tRL", "tBode", "tStep", "t4"])
def test_exportar_pdf(page, tile, tmp_path):
    page.click(f"#{tile} [data-pdf]")
    page.fill("#fgW", "12")
    page.fill("#fgH", "8")
    page.fill("#fgF", "9")
    with page.expect_download() as dl:
        page.click("#fgOk")
    path = tmp_path / dl.value.suggested_filename
    dl.value.save_as(path)
    w, h = pdf_ok(path.read_bytes())
    assert w == pytest.approx(12 / 2.54 * 72, abs=0.05)
    assert h == pytest.approx(8 / 2.54 * 72, abs=0.05)


# ---------------------------------------------------------------- estado salvo

BAD_STATES = [
    '{"C":{"K":1,"els":[{"id":1,"kind":"pole","re":null,"im":0}]}}',
    '{"C":{"K":2,"els":[{"id":1,"kind":"pole","re":-1,"im":0},{"id":1,"kind":"zero","re":-2,"im":0}]}}',
    '{"tfin":"abc","resp":null,"req":{"sos":"x","sts":null}}',
    '{"designs":[{"name":"a","C":{"K":1},"cmp":true},{"name":"b","C":{"K":1,"els":[]},"cmp":true}]}',
    '{"C":{"K":0,"els":[]},"G":"","cfg":7,"v4":"xyz"}',
    'isto não é json',
]


@pytest.mark.parametrize("state", BAD_STATES)
def test_estado_salvo_corrompido_nao_quebra(browser, state):
    """Regressão: um estado antigo ou corrompido no localStorage não pode quebrar a página."""
    ctx = browser.new_context(viewport={"width": 1500, "height": 900})
    ctx.add_init_script(f"try{{localStorage.setItem('siso-designer-v1',{state!r})}}catch(e){{}}")
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
    pg.goto(PAGE)
    pg.wait_for_timeout(1000)
    assert errs == []
    assert "Erro" not in pg.inner_text("#stepInfo")
    assert pg.inner_text("#bInfo").startswith("MF")
    # o gráfico de degrau desenhou a curva (há pixels azuis na área do gráfico)
    blue = pg.evaluate("""()=>{const c=document.querySelector('#pStep canvas'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;
        for(let k=0;k<d.length;k+=4)if(d[k+2]>180&&d[k]<120&&d[k+1]<140)n++;return n;}""")
    assert blue > 200
    ctx.close()


def test_restaurar_padroes(browser):
    ctx = browser.new_context(viewport={"width": 1500, "height": 900})
    pg = ctx.new_page()
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
    pg.goto(PAGE)
    pg.wait_for_timeout(800)
    pg.fill("#inK", "7")
    pg.press("#inK", "Enter")
    pg.wait_for_timeout(300)
    pg.click("#bHelp")
    pg.click("#bReset")
    pg.wait_for_timeout(1200)
    assert pg.input_value("#inK") == "1"
    ctx.close()


def test_t_final_curto_avisa_e_nao_fica_salvo(browser):
    """Regressão: t final = 0.01 ficou salvo no navegador e o degrau parecia quebrado."""
    ctx = browser.new_context(viewport={"width": 1500, "height": 900})
    ctx.add_init_script("try{if(!sessionStorage.getItem('x')){sessionStorage.setItem('x','1');"
                        "localStorage.setItem('siso-designer-v1','{\"tfin\":\"0.01\"}')}}catch(e){}")
    pg = ctx.new_page()
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
    pg.goto(PAGE)
    pg.wait_for_timeout(800)
    # valor antigo no estado salvo é ignorado
    assert pg.input_value("#tfin") == ""
    assert num(pg.inner_text("#stepInfo"), r"tr ([\d.]+) s") == pytest.approx(8.33, rel=0.02)
    # valor curto digitado: aviso + botão para voltar ao automático
    pg.fill("#tfin", "0.01")
    pg.press("#tfin", "Enter")
    pg.wait_for_timeout(400)
    assert "curto demais" in pg.inner_text("#stepInfo")
    pg.click("#tfAutoBtn")
    pg.wait_for_timeout(400)
    assert pg.input_value("#tfin") == "" and "curto demais" not in pg.inner_text("#stepInfo")
    # e não sobrevive a um recarregamento
    pg.fill("#tfin", "0.01")
    pg.press("#tfin", "Enter")
    pg.wait_for_timeout(300)
    pg.reload()
    pg.wait_for_timeout(800)
    assert pg.input_value("#tfin") == ""
    assert "curto demais" not in pg.inner_text("#stepInfo")
    ctx.close()


# ---------------------------------------------------------------- características do degrau

def step_menu(pg, item):
    box = pg.locator("#pStep canvas").bounding_box()
    pg.mouse.click(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.5, button="right")
    pg.click(f'#ctx button:has-text("{item}")')
    pg.wait_for_timeout(300)


def checked(pg, item):
    box = pg.locator("#pStep canvas").bounding_box()
    pg.mouse.click(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.5, button="right")
    on = pg.eval_on_selector(f'#ctx button:has-text("{item}") .ck', "e=>e.textContent==='✓'")
    pg.keyboard.press("Escape")
    return on


def pid_design(pg):
    pg.click("#bPid")
    pg.fill("#pdW", "0.8")
    pg.click("#pdOk")
    pg.wait_for_timeout(600)


def test_menu_caracteristicas_liga_e_desliga(page):
    assert checked(page, "Resposta de pico") and checked(page, "Tempo de acomodação")
    assert not checked(page, "Tempo de subida")
    step_menu(page, "Tempo de subida")
    assert checked(page, "Tempo de subida")
    step_menu(page, "Resposta de pico")
    assert not checked(page, "Resposta de pico")


def test_rotulo_do_pico_mostra_sobressinal(page):
    pid_design(page)  # sobressinal ≈ 25 %
    # clica no marcador de pico (procura pixels azuis do marcador ao redor do máximo)
    info = page.inner_text("#stepInfo")
    os_ = num(info, r"Sobressinal ([\d.]+) %")
    box = page.locator("#pStep canvas").bounding_box()
    # varre a área do gráfico procurando um ponto que, ao passar o mouse, mostre o pico
    found = False
    for fx in [i / 60 for i in range(2, 40)]:
        for fy in [i / 40 for i in range(2, 20)]:
            page.mouse.move(box["x"] + box["width"] * fx, box["y"] + box["height"] * fy)
            if "Resposta de pico" in page.inner_text("#status"):
                page.mouse.click(box["x"] + box["width"] * fx, box["y"] + box["height"] * fy)
                found = True
                break
        if found:
            break
    assert found, "marcador de pico não encontrado"
    st = page.inner_text("#status")
    os_txt = re.search(r"Sobressinal ([\d.]+) %", info).group(1)
    assert os_ > 20 and f"Sobressinal: {os_txt} %" in st


def test_opcoes_mudam_faixa_de_acomodacao(page):
    pid_design(page)
    ts2 = num(page.inner_text("#stepInfo"), r"ts\(2%\) ([\d.]+) s")
    step_menu(page, "Opções das características")
    page.fill("#chS", "5")
    page.click("#chOk")
    page.wait_for_timeout(400)
    ts5 = num(page.inner_text("#stepInfo"), r"ts\(5%\) ([\d.]+) s")
    assert ts5 < ts2


def test_normalizar(page):
    page.fill("#inK", "2")
    page.press("#inK", "Enter")
    page.check("#sDY")
    page.wait_for_timeout(300)
    step_menu(page, "Normalizar")
    assert checked(page, "Normalizar")
    assert page.errors == []
