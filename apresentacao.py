"""Abre a apresentação de Comunicações I no navegador padrão."""
import argparse
import base64
import json
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from experimentos import PADROES, RAIZ, parametros

INTERFACE = RAIZ / "apresentacao"
RESULTADOS = RAIZ / "resultados"
LIMITE_WAV = 16 * 1024 * 1024


class Servidor(ThreadingHTTPServer):
    def __init__(self, sessao, porta=0):
        self.sessao = sessao
        self.calculando = threading.Lock()
        super().__init__(("127.0.0.1", porta), Pagina)
        self.url = f"http://127.0.0.1:{self.server_port}"


class Pagina(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def responder(self, conteudo, tipo, status=200):
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(conteudo)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(conteudo)

    def json(self, dados, status=200):
        self.responder(json.dumps(dados, ensure_ascii=False).encode(), "application/json", status)

    def do_GET(self):
        if not self.host_local():
            return self.send_error(403)
        rota = unquote(urlsplit(self.path).path)
        if rota == "/padroes":
            return self.json(PADROES)
        if rota in ("/", "/tela.js", "/estilo.css"):
            caminho = INTERFACE / (rota[1:] or "index.html")
        elif rota == "/relatorio.pdf":
            caminho = RAIZ / "relatorio" / "main.pdf"
        elif re.fullmatch(r"/original/(topico4/)?[\w.-]+\.(png|wav|csv)", rota):
            caminho = RESULTADOS / rota.removeprefix("/original/")
        elif re.fullmatch(r"/ensaios/[\w-]+/(evidencias/)?[\w.-]+\.(png|wav|csv|txt|json)", rota):
            caminho = self.server.sessao / rota.removeprefix("/ensaios/")
        else:
            return self.send_error(404)
        if not caminho.is_file():
            return self.send_error(404)
        self.responder(caminho.read_bytes(), mimetypes.guess_type(caminho.name)[0] or "application/octet-stream")

    def host_local(self):
        porta = self.server.server_port
        return self.headers.get("Host") in (f"127.0.0.1:{porta}", f"localhost:{porta}")

    def do_POST(self):
        origem = "http://" + self.headers.get("Host", "")
        if not self.host_local() or self.headers.get("Origin") != origem or self.headers.get_content_type() != "application/json":
            return self.json({"erro": "Solicitação inválida."}, 403)
        if self.path == "/encerrar":
            self.json({"encerrado": True})
            threading.Thread(target=self.server.shutdown).start()
            return
        if self.path != "/simular":
            return self.send_error(404)
        if not self.server.calculando.acquire(blocking=False):
            return self.json({"erro": "Já existe uma simulação em andamento."}, 409)
        pasta = None
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            if not 0 < tamanho <= 4 * ((LIMITE_WAV + 2) // 3) + 4096:
                raise ValueError("Escolha um WAV de até 16 MiB.")
            pedido = json.loads(self.rfile.read(tamanho))
            if not isinstance(pedido, dict):
                raise ValueError("Solicitação inválida.")
            grupo = pedido.get("grupo")
            p = {} if grupo == "verificar" else parametros(grupo, pedido.get("parametros"))
            pasta = Path(tempfile.mkdtemp(dir=self.server.sessao))
            wav = RAIZ / "audio.wav"
            if grupo == "sinais" and pedido.get("wav") is not None:
                dados = base64.b64decode(pedido["wav"], validate=True)
                if len(dados) > LIMITE_WAV or dados[:4] not in (b"RIFF", b"RIFX", b"RF64") or dados[8:12] != b"WAVE":
                    raise ValueError("Selecione um arquivo WAV válido de até 16 MiB.")
                nome = Path(pedido.get("nome", "mensagem.wav")).name
                if not nome.lower().endswith(".wav"):
                    raise ValueError("Selecione um arquivo com extensão .wav.")
                (pasta / "entrada").mkdir()
                wav = pasta / "entrada" / nome
                wav.write_bytes(dados)
            with (pasta / "execucao.txt").open("w") as log:
                processo = subprocess.run(
                    [sys.executable, str(RAIZ / "experimentos.py"), grupo, str(pasta), str(wav)],
                    input=json.dumps(p), text=True, stdout=log, stderr=subprocess.STDOUT,
                )
            registro = (pasta / "execucao.txt").read_text()
            if processo.returncode:
                raise ValueError("O ensaio falhou. " + registro.strip().splitlines()[-1])
            self.json(dict(base=f"/ensaios/{pasta.name}/", arquivos=sorted(f.name for f in pasta.iterdir() if f.is_file()),
                           registro=registro, parametros=p))
        except (ValueError, TypeError, OverflowError) as erro:
            if pasta:
                shutil.rmtree(pasta)
            self.json({"erro": str(erro)}, 400)
        finally:
            self.server.calculando.release()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sem-janelas", action="store_true", help="inicia o servidor sem abrir uma aba automaticamente")
    parser.add_argument("--porta", type=int, default=0, help="porta local (padrão: livre)")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="comunicacoes-fm-") as sessao, Servidor(Path(sessao), args.porta) as servidor:
        print(f"Apresentação de Comunicações I em {servidor.url}", flush=True)
        if not args.sem_janelas:
            webbrowser.open(servidor.url)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass
        # Um ensaio em andamento termina antes da limpeza do diretório temporário.
        with servidor.calculando:
            pass


if __name__ == "__main__":
    main()
