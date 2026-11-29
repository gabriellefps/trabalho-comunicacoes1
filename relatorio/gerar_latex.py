"""Gera main.tex e o pacote do Overleaf a partir das fontes do relatório."""
from pathlib import Path
import re
import zipfile


def converter_titulos(texto):
    texto = re.sub(r"<!--.*?-->\s*", "", texto, flags=re.S)
    texto = re.sub(r"^## (.+)$", r"\\subsection{\1}", texto, flags=re.M)
    return re.sub(r"^# (.+)$", r"\\section{\1}", texto, flags=re.M)


def main():
    base = Path(__file__).resolve().parent
    preambulo = (base / "preambulo.tex").read_text(encoding="utf-8")
    corpo = converter_titulos((base / "main.md").read_text(encoding="utf-8"))
    texto = (
        "% Gerado de main.md e preambulo.tex; edite essas fontes.\n"
        + preambulo.rstrip()
        + "\n\n\\begin{document}\n\n"
        + corpo.strip()
        + "\n\n\\end{document}\n"
    )
    imagens = re.findall(
        r"\\includegraphics(?:\[[^\]]*\])?\s*\{([^}]+)\}", texto
    )
    arquivos = ["main.tex", "main.md", "preambulo.tex", "gerar_latex.py", "LEIA-ME.txt"]
    arquivos += [f"figuras/{nome}" for nome in dict.fromkeys(imagens)]
    for nome in arquivos[1:]:
        if not (base / nome).is_file():
            raise FileNotFoundError(f"Arquivo necessário ao relatório: {nome}")
    (base / "main.tex").write_text(texto, encoding="utf-8")
    with zipfile.ZipFile(base / "relatorio-overleaf.zip", "w", zipfile.ZIP_DEFLATED) as pacote:
        for nome in arquivos:
            pacote.write(base / nome, nome)
    print("Gerados: relatorio/main.tex e relatorio/relatorio-overleaf.zip")
    print("Compile main.tex com XeLaTeX ou: tectonic relatorio/main.tex")


if __name__ == "__main__":
    assert converter_titulos("# A\n## B\n\\section*{C}\n") == (
        "\\section{A}\n\\subsection{B}\n\\section*{C}\n"
    )
    main()
