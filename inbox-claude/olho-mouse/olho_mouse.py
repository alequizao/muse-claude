#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OlhoMouse (Python) - olho e mouse do Muse no ALEX-VLT.

Pedido do Alex (18/12/2026): codigo Python na pasta Muse da area de
trabalho da ALEX-VLT. Quando o Alex pede algo ao Muse (nuvem), o Muse
manda o comando pelo relay e este agente executa na maquina:
printar a tela, mover o mouse, clicar, digitar, tecla, status, login.

- Somente biblioteca padrao do Python 3 (nada para instalar).
- Servidor HTTP somente em 127.0.0.1 (teste local / Muse da maquina).
- Poll de saida HTTPS para o relay (nenhuma porta aberta no PC).
- Print leve: PNG reduzido (largura padrao 1280) codificado com zlib.
- Token/senhas NUNCA neste arquivo nem no repo: ficam no config.json
  local (ao lado deste arquivo ou em %LOCALAPPDATA%\\OlhoMouse\\config.json,
  reaproveitando o config do agente PowerShell atual).

Uso:
  python olho_mouse.py            # sobe o agente (servidor local + relay)
  python olho_mouse.py status     # CLI local (Muse da maquina)
  python olho_mouse.py print [arquivo.png]
  python olho_mouse.py mover X Y
  python olho_mouse.py clicar X Y [esquerdo|direito|duplo]
  python olho_mouse.py digitar "texto"
  python olho_mouse.py tecla enter|tab|esc|ctrl+a|alt+tab|f5...
"""
import base64
import ctypes
import ctypes.wintypes as wt
import json
import os
import struct
import sys
import threading
import time
import urllib.request
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))


def carregar_config():
    candidatos = [
        os.path.join(BASE, "config.json"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "OlhoMouse", "config.json"),
    ]
    for caminho in candidatos:
        if caminho and os.path.isfile(caminho):
            with open(caminho, "r", encoding="utf-8-sig") as f:
                cfg = json.load(f)
            cfg["_config_path"] = caminho
            return cfg
    raise SystemExit(
        "config.json nao encontrado (ao lado do olho_mouse.py ou em "
        "%LOCALAPPDATA%\\OlhoMouse\\config.json). Nao crie token neste arquivo."
    )


CFG = carregar_config()
TOKEN = str(CFG.get("token", ""))
PORTA = int(CFG.get("porta", 47951))
RELAY = str(CFG.get("relay_url", "")).rstrip("/")
LARGURA_PRINT = int(CFG.get("print_largura", 1280))
PERFIS = CFG.get("perfis", {}) or {}

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)


# ---------------------------------------------------------------- tela
class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wt.DWORD), ("biWidth", wt.LONG), ("biHeight", wt.LONG),
        ("biPlanes", wt.WORD), ("biBitCount", wt.WORD),
        ("biCompression", wt.DWORD), ("biSizeImage", wt.DWORD),
        ("biXPelsPerMeter", wt.LONG), ("biYPelsPerMeter", wt.LONG),
        ("biClrUsed", wt.DWORD), ("biClrImportant", wt.DWORD),
    ]


def tela_virtual():
    # SM_XVIRTUALSCREEN=76, SM_YVIRTUALSCREEN=77, SM_CXVIRTUALSCREEN=78, SM_CYVIRTUALSCREEN=79
    x = user32.GetSystemMetrics(76)
    y = user32.GetSystemMetrics(77)
    w = user32.GetSystemMetrics(78)
    h = user32.GetSystemMetrics(79)
    if w <= 0 or h <= 0:  # fallback monitor primario
        x, y = 0, 0
        w, h = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    return x, y, w, h


def capturar_bgra():
    x, y, w, h = tela_virtual()
    hdc_tela = user32.GetDC(None)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_tela)
    bmp = gdi32.CreateCompatibleBitmap(hdc_tela, w, h)
    antigo = gdi32.SelectObject(hdc_mem, bmp)
    SRCCOPY, CAPTUREBLT = 0x00CC0020, 0x40000000
    gdi32.BitBlt(hdc_mem, 0, 0, w, h, hdc_tela, x, y, SRCCOPY | CAPTUREBLT)
    info = BITMAPINFOHEADER()
    info.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    info.biWidth, info.biHeight = w, -h  # top-down
    info.biPlanes, info.biBitCount, info.biCompression = 1, 32, 0
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(hdc_mem, bmp, 0, h, buf, ctypes.byref(info), 0)
    gdi32.SelectObject(hdc_mem, antigo)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(hdc_mem)
    user32.ReleaseDC(None, hdc_tela)
    return buf.raw, x, y, w, h


def png_de_bgra(dados, w, h, largura_max):
    """Reduz (nearest) e codifica PNG RGB com zlib. Retorna (bytes, w2, h2)."""
    if largura_max and w > largura_max:
        passo = w / float(largura_max)
        w2 = largura_max
        h2 = max(1, int(h / passo))
    else:
        passo, w2, h2 = 1.0, w, h
    linhas = []
    for j in range(h2):
        src_y = min(h - 1, int(j * passo))
        base = src_y * w * 4
        linha = bytearray(1 + w2 * 3)
        pos = 1
        for i in range(w2):
            o = base + min(w - 1, int(i * passo)) * 4
            linha[pos] = dados[o + 2]      # R (BGRA -> RGB)
            linha[pos + 1] = dados[o + 1]  # G
            linha[pos + 2] = dados[o]      # B
            pos += 3
        linhas.append(bytes(linha))
    bruto = b"".join(linhas)

    def chunk(tipo, dados_chunk):
        return (struct.pack(">I", len(dados_chunk)) + tipo + dados_chunk
                + struct.pack(">I", zlib.crc32(tipo + dados_chunk) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", w2, h2, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bruto, 6)) + chunk(b"IEND", b""))
    return png, w2, h2


def pasta_capturas():
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    if not os.path.isdir(desktop):
        desktop = os.path.join(os.path.expanduser("~"), "Area de Trabalho")
    pasta = os.path.join(desktop, "Muse")
    os.makedirs(pasta, exist_ok=True)
    return pasta


# ---------------------------------------------------------------- mouse/teclado
class POINT(ctypes.Structure):
    _fields_ = [("x", wt.LONG), ("y", wt.LONG)]


def cursor():
    p = POINT()
    user32.GetCursorPos(ctypes.byref(p))
    return {"x": p.x, "y": p.y}


def mover(x, y):
    user32.SetCursorPos(int(x), int(y))
    return cursor()


def clicar(x, y, botao="esquerdo"):
    mover(x, y)
    time.sleep(0.12)  # regra do Alex: mover ate o elemento antes de clicar
    pares = {
        "esquerdo": (0x0002, 0x0004),
        "direito": (0x0008, 0x0010),
        "meio": (0x0020, 0x0040),
    }
    vezes = 2 if botao == "duplo" else 1
    down, up = pares.get(botao, pares["esquerdo"])
    for _ in range(vezes):
        user32.mouse_event(down, 0, 0, 0, None)
        time.sleep(0.05)
        user32.mouse_event(up, 0, 0, 0, None)
        time.sleep(0.09)
    return cursor()


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wt.WORD), ("wScan", wt.WORD), ("dwFlags", wt.DWORD),
                ("time", wt.DWORD), ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]


class INPUT(ctypes.Structure):
    class _U(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT), ("pad", ctypes.c_byte * 32)]
    _fields_ = [("type", wt.DWORD), ("u", _U)]


def _enviar_tecla(vk=0, scan=0, flags=0):
    inp = INPUT()
    inp.type = 1  # INPUT_KEYBOARD
    inp.u.ki.wVk = vk
    inp.u.ki.wScan = scan
    inp.u.ki.dwFlags = flags
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def digitar(texto):
    KEYEVENTF_UNICODE, KEYEVENTF_KEYUP = 0x0004, 0x0002
    for ch in str(texto):
        if ch == "\n":
            tecla("enter")
            continue
        _enviar_tecla(scan=ord(ch), flags=KEYEVENTF_UNICODE)
        _enviar_tecla(scan=ord(ch), flags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP)
        time.sleep(0.005)
    return {"ok": True}


VK = {
    "enter": 0x0D, "tab": 0x09, "esc": 0x1B, "escape": 0x1B,
    "backspace": 0x08, "delete": 0x2E, "del": 0x2E, "space": 0x20,
    "espaco": 0x20, "home": 0x24, "end": 0x23, "pageup": 0x21,
    "pagedown": 0x22, "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27,
    "cima": 0x26, "baixo": 0x28, "esquerda": 0x25, "direita": 0x27,
    "ctrl": 0x11, "control": 0x11, "alt": 0x12, "shift": 0x10, "win": 0x5B,
}
VK.update({"f%d" % i: 0x70 + i - 1 for i in range(1, 13)})


def tecla(nome):
    partes = [p.strip().lower() for p in str(nome).split("+") if p.strip()]
    vks = []
    for p in partes:
        if p in VK:
            vks.append(VK[p])
        elif len(p) == 1:
            vks.append(user32.VkKeyScanW(ord(p)) & 0xFF)
        else:
            raise ValueError("tecla desconhecida: %s" % p)
    for vk in vks:
        _enviar_tecla(vk=vk)
        time.sleep(0.03)
    for vk in reversed(vks):
        _enviar_tecla(vk=vk, flags=0x0002)
    return {"ok": True}


# ---------------------------------------------------------------- comandos
def executar(cmd):
    acao = str(cmd.get("acao", "")).lower()
    if acao == "status":
        x, y, w, h = tela_virtual()
        return {"ok": True, "maquina": os.environ.get("COMPUTERNAME", ""),
                "tela": {"x0": x, "y0": y, "largura": w, "altura": h},
                "cursor": cursor(), "agente": "olho_mouse.py"}
    if acao == "cursor":
        return {"ok": True, "cursor": cursor()}
    if acao == "print":
        dados, x, y, w, h = capturar_bgra()
        largura = int(cmd.get("largura", LARGURA_PRINT) or 0)
        png, w2, h2 = png_de_bgra(dados, w, h, largura)
        resp = {"ok": True, "png_base64": base64.b64encode(png).decode(),
                "largura": w2, "altura": h2, "x0": x, "y0": y,
                "tela_largura": w, "tela_altura": h, "bytes": len(png)}
        if cmd.get("salvar"):
            pasta = pasta_capturas()
            rot = "".join(c for c in str(cmd.get("rotulo", "")) if c.isalnum() or c in "-_")[:40]
            nome = time.strftime("captura-%Y%m%d-%H%M%S") + "-%03d" % (int(time.time() * 1000) % 1000) + ("-" + rot if rot else "") + ".png"
            caminho = os.path.join(pasta, nome)
            with open(caminho, "wb") as f:
                f.write(png)
            with open(os.path.join(pasta, "ultima-captura.png"), "wb") as f:
                f.write(png)
            # guarda so as 300 capturas mais recentes
            antigas = sorted(n for n in os.listdir(pasta) if n.startswith("captura-") and n.endswith(".png"))
            for n in antigas[:-300]:
                try:
                    os.remove(os.path.join(pasta, n))
                except OSError:
                    pass
            resp["arquivo"] = caminho
        return resp
    if acao == "mover":
        return {"ok": True, "cursor": mover(cmd["x"], cmd["y"])}
    if acao == "clicar":
        return {"ok": True, "cursor": clicar(cmd["x"], cmd["y"],
                                             str(cmd.get("botao", "esquerdo")))}
    if acao == "digitar":
        return digitar(cmd.get("texto", ""))
    if acao == "tecla":
        return tecla(cmd.get("tecla", ""))
    if acao == "login":
        perfil = str(cmd.get("perfil", ""))
        dados_perfil = PERFIS.get(perfil)
        if not dados_perfil:
            return {"ok": False, "erro": "perfil nao configurado: %s" % perfil}
        if cmd.get("x") is not None and cmd.get("y") is not None:
            clicar(cmd["x"], cmd["y"])
            time.sleep(0.2)
        digitar(dados_perfil.get("usuario", ""))
        tecla("tab")
        time.sleep(0.1)
        digitar(dados_perfil.get("senha", ""))  # senha nunca sai da maquina
        if str(cmd.get("confirmar", "")).lower() != "nenhum":
            if cmd.get("ok_x") is not None and cmd.get("ok_y") is not None:
                clicar(cmd["ok_x"], cmd["ok_y"])
            else:
                tecla("enter")
        return {"ok": True, "perfil": perfil}
    return {"ok": False, "erro": "acao desconhecida: %s" % acao}


# ---------------------------------------------------------------- servidor local
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _json(self, obj, codigo=200):
        corpo = json.dumps(obj).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _autorizado(self):
        return bool(TOKEN) and self.headers.get("X-Token", "") == TOKEN

    def do_GET(self):
        if not self._autorizado():
            return self._json({"ok": False, "erro": "token invalido"}, 401)
        if self.path.rstrip("/") in ("", "/status"):
            return self._json(executar({"acao": "status"}))
        if self.path.rstrip("/") == "/print":
            dados, x, y, w, h = capturar_bgra()
            png, w2, h2 = png_de_bgra(dados, w, h, LARGURA_PRINT)
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("X-Tela-Largura", str(w))
            self.send_header("X-Tela-Altura", str(h))
            self.send_header("Content-Length", str(len(png)))
            self.end_headers()
            self.wfile.write(png)
            return
        return self._json({"ok": False, "erro": "rota desconhecida"}, 404)

    def do_POST(self):
        if not self._autorizado():
            return self._json({"ok": False, "erro": "token invalido"}, 401)
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            cmd = json.loads(self.rfile.read(tamanho) or b"{}")
            return self._json(executar(cmd))
        except Exception as e:  # nao vaza segredo: so a mensagem do erro
            return self._json({"ok": False, "erro": str(e)}, 400)


# ---------------------------------------------------------------- relay (poll de saida)
def _relay_req(metodo, caminho, payload=None):
    req = urllib.request.Request(
        RELAY + caminho, method=metodo,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"X-Token": TOKEN, "Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0 OlhoMousePython"})
    with urllib.request.urlopen(req, timeout=10) as r:
        corpo = r.read()
        return json.loads(corpo) if corpo else {}


def loop_relay():
    while True:
        try:
            cmd = _relay_req("GET", "/comando")
            if cmd and cmd.get("id") and cmd.get("acao"):
                # Todo print pedido pelo relay fica salvo em Desktop\Muse,
                # para o Muse do PC ver a mesma captura (salvar:false desliga).
                if str(cmd.get("acao", "")).lower() == "print" and "salvar" not in cmd:
                    cmd["salvar"] = True
                try:
                    resultado = executar(cmd)
                except Exception as e:
                    resultado = {"ok": False, "erro": str(e)}
                _relay_req("POST", "/resultado",
                           {"id": cmd["id"], "resultado": resultado})
            else:
                time.sleep(0.3)
        except Exception:
            time.sleep(2)


def servir():
    # Uma instancia so: no Windows o SO_REUSEADDR deixa duas copias ouvirem a
    # mesma porta e as duas pegarem o mesmo comando do relay (texto duplicado).
    class Servidor(ThreadingHTTPServer):
        allow_reuse_address = False
    try:
        srv = Servidor(("127.0.0.1", PORTA), Handler)
    except OSError:
        print("Ja existe um OlhoMouse rodando na porta %d; saindo." % PORTA)
        return
    if RELAY:
        threading.Thread(target=loop_relay, daemon=True).start()
        print("Relay: %s (poll 0,3s)" % RELAY)
    print("OlhoMouse Python em http://127.0.0.1:%d (so local)" % PORTA)
    srv.serve_forever()


# ---------------------------------------------------------------- CLI local
def cli(argv):
    if not argv:
        servir()
        return
    acao = argv[0].lower()
    if acao == "print":
        r = executar({"acao": "print", "salvar": len(argv) < 2})
        if len(argv) > 1:
            with open(argv[1], "wb") as f:
                f.write(base64.b64decode(r.pop("png_base64")))
            r["arquivo"] = argv[1]
        else:
            r.pop("png_base64", None)
        print(json.dumps(r, ensure_ascii=False))
    elif acao in ("mover", "clicar"):
        cmd = {"acao": acao, "x": int(argv[1]), "y": int(argv[2])}
        if acao == "clicar" and len(argv) > 3:
            cmd["botao"] = argv[3]
        print(json.dumps(executar(cmd), ensure_ascii=False))
    elif acao == "digitar":
        print(json.dumps(executar({"acao": "digitar", "texto": " ".join(argv[1:])})))
    elif acao == "tecla":
        print(json.dumps(executar({"acao": "tecla", "tecla": argv[1]})))
    elif acao in ("status", "cursor"):
        print(json.dumps(executar({"acao": acao}), ensure_ascii=False))
    else:
        print(__doc__)
        raise SystemExit(2)


if __name__ == "__main__":
    cli(sys.argv[1:])
