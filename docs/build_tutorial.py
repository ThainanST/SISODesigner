"""Copia docs/tutorial.md para dentro de docs/tutorial.html.

A página do tutorial (tutorial.html) mostra o mesmo texto do tutorial.md,
com fórmulas, figuras e os links "Fazendo junto". Depois de editar o
tutorial.md, rode:

    python docs/build_tutorial.py

Os testes (tests/test_siso.py) falham se as duas cópias estiverem diferentes.
"""
from pathlib import Path

DOCS = Path(__file__).resolve().parent
START, END = "<!--MD-START-->", "<!--MD-END-->"


def build() -> bool:
    md = (DOCS / "tutorial.md").read_text(encoding="utf-8")
    if "</script" in md.lower():
        raise SystemExit("tutorial.md não pode conter '</script'")
    html_path = DOCS / "tutorial.html"
    html = html_path.read_text(encoding="utf-8")
    a, b = html.index(START) + len(START), html.index(END)
    new = html[:a] + "\n" + md.rstrip("\n") + "\n" + html[b:]
    if new != html:
        html_path.write_text(new, encoding="utf-8")
        return True
    return False


if __name__ == "__main__":
    print("tutorial.html atualizado" if build() else "tutorial.html já estava em dia")
