#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OlhoMouse (Python) v2 - olho e mouse do Muse no ALEX-VLT.

Pedido do Alex (18/12/2026): codigo Python na pasta Muse da area de
trabalho da ALEX-VLT. Quando o Alex pede algo ao Muse (nuvem), o Muse
manda o comando pelo relay e este agente executa na maquina:
printar a tela, mover o mouse, clicar, digitar, tecla, status, login.

Novidades da v2 (18/12/2026):
- Print JPEG leve via GDI+ (qualidade configuravel), fallback PNG zlib.
  Resposta traz formato/mime/imagem_base64 e, por compatibilidade,
  jpeg_base64 ou png_base64 conforme o formato.
- "salvar": false e respeitado de verdade. Print pelo relay NAO salva
  mais por padrao (so salva se o comando pedir salvar:true, ou se o
  config tiver "salvar_print_relay": true). Rotacao curta das capturas
  salvas (padrao: ultimas 30, config "capturas_max").
- Recorte/zoom de regiao no print, cursor desenhado opcional.
- Acoes novas: esperar, scroll, arrastar, janela (focada), zoom.
- Relay com retry/backoff exponencial + jitter e timeouts no config.
- Log local rotativo SEM segredos (nunca token, senha ou texto digitado).
- Token comparado com hmac.compare_digest; corpo local limitado.
- DPI awareness (coordenadas reais em telas com escala > 100%).
- Comandos serializados com lock (relay e servidor local nao se atropelam).
- status traz versao, uptime e janela focada.
- Porta ocupada ao subir: localiza o PID dono de 127.0.0.1:porta
  (netstat), encerra SO esse processo (taskkill /PID /F, nunca o
  proprio PID), aguarda liberar e sobe. Desliga com
  "matar_processo_porta": false no config.
- OCR nao entrou: nao ha OCR na biblioteca padrao; sem instalar nada,
  nao da. Se um dia quiser, e via Windows.Media.Ocr (WinRT) a parte.

- Somente biblioteca padrao do Python 3 (nada para instalar).
- Servidor HTTP somente em 127.0.0.1 (teste local / Muse da maquina).
- Poll de saida HTTPS para o relay (nenhuma porta aberta no PC).
- Token/senhas NUNCA neste arquivo nem no repo: ficam no config.json
  local (ao lado deste arquivo ou em %LOCALAPPDATA%\\OlhoMouse\\config.json,
  reaproveitando o config do agente PowerShell atual).

Config opcional (alem de token/porta/relay_url/perfis):
  print_largura (1280), print_formato ("jpeg"|"png"), print_qualidade (80),
  capturas_max (30), salvar_print_relay (false), relay_timeout (15),
  poll_intervalo (0.3), matar_processo_porta (true)

Uso:
  python olho_mouse.py            # sobe o agente (servidor local + relay)
  python olho_mouse.py status     # CLI local (Muse da maquina)
  python olho_mouse.py print [arquivo.jpg] [--png]
  python olho_mouse.py mover X Y
  python olho_mouse.py clicar X Y [esquerdo|direito|duplo]
  python olho_mouse.py scroll X Y DELTA
  python olho_mouse.py arrastar X1 Y1 X2 Y2
  python olho_mouse.py digitar "texto"
  python olho_mouse.py tecla enter|tab|esc|ctrl+a|alt+tab|f5...
  python olho_mouse.py janela
"""
import base64
import ctypes
import ctypes.wintypes as wt
import hmac
import json
import os
import random
import struct
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSAO = "2.1.0"
BASE = os.path.dirname(os.path.abspath(__file__))
INICIO = time.time()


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
FORMATO_PRINT = str(CFG.get("print_formato", "jpeg")).lower()
QUALIDADE_PRINT = max(30, min(95, int(CFG.get("print_qualidade", 80))))
CAPTURAS_MAX = max(1, int(CFG.get("capturas_max", 30)))
SALVAR_PRINT_RELAY = bool(CFG.get("salvar_print_relay", False))
RELAY_TIMEOUT = float(CFG.get("relay_timeout", 15))
POLL_INTERVALO = float(CFG.get("poll_intervalo", 0.3))
MATAR_PROCESSO_PORTA = bool(CFG.get("matar_processo_porta", True))
PERFIS = CFG.get("perfis", {}) or {}

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

# DPI awareness: sem isso, em tela com escala 125%/150% as coordenadas do
# print e do clique nao batem. -4 = PER_MONITOR_AWARE_V2.
try:
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass

_LOCK = threading.RLock()


# ---------------------------------------------------------------- log (sem segredos)
def _caminho_log():
    pasta = os.path.join(os.environ.get("LOCALAPPDATA", "") or BASE, "OlhoMouse")
    try:
        os.makedirs(pasta, exist_ok=True)
        return os.path.join(pasta, "olho_mouse.log")
    except OSError:
        return os.path.join(BASE, "olho_mouse.log")


_LOG = _caminho_log()
_LOG_LOCK = threading.Lock()


def log(msg):
    """Log local rotativo (512 KB, 1 backup). Nunca passe segredo aqui."""
    try:
        with _LOG_LOCK:
            if os.path.isfile(_LOG) and os.path.getsize(_LOG) > 512 * 1024:
                try:
                    os.replace(_LOG, _LOG + ".1")
                except OSError:
                    pass
            with open(_LOG, "a", encoding="utf-8") as f:
                f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
    except OSError:
        pass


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
    return bytearray(buf.raw), x, y, w, h


def recortar_bgra(dados, w, h, rx, ry, rw, rh):
    """Recorta regiao (coordenadas relativas a imagem). Retorna (dados, rw, rh)."""
    rx = max(0, min(w - 1, int(rx)))
    ry = max(0, min(h - 1, int(ry)))
    rw = max(1, min(w - rx, int(rw)))
    rh = max(1, min(h - ry, int(rh)))
    if rx == 0 and ry == 0 and rw == w and rh == h:
        return dados, w, h
    saida = bytearray(rw * rh * 4)
    for j in range(rh):
        src = ((ry + j) * w + rx) * 4
        saida[j * rw * 4:(j + 1) * rw * 4] = dados[src:src + rw * 4]
    return saida, rw, rh


def desenhar_cursor_bgra(dados, w, h, cx, cy):
    """Desenha seta simples (branca com borda preta) na posicao do cursor."""
    seta = [
        "X...........",
        "XX..........",
        "XWX.........",
        "XWWX........",
        "XWWWX.......",
        "XWWWWX......",
        "XWWWWWX.....",
        "XWWWWWWX....",
        "XWWWWWWWX...",
        "XWWWWXXXXX..",
        "XWWXWWX.....",
        "XWX.XWWX....",
        "XX..XWWX....",
        "X....XWWX...",
        ".....XWWX...",
        "......XX....",
    ]
    for j, linha in enumerate(seta):
        for i, ch in enumerate(linha):
            px, py = cx + i, cy + j
            if 0 <= px < w and 0 <= py < h and ch != ".":
                o = (py * w + px) * 4
                v = 255 if ch == "W" else 0
                dados[o] = dados[o + 1] = dados[o + 2] = v
                dados[o + 3] = 255
    return dados


def _dimensoes_reduzidas(w, h, largura_max):
    if largura_max and w > largura_max:
        passo = w / float(largura_max)
        return largura_max, max(1, int(h / passo)), passo
    return w, h, 1.0


def png_de_bgra(dados, w, h, largura_max):
    """Reduz (nearest) e codifica PNG RGB com zlib. Retorna (bytes, w2, h2)."""
    w2, h2, passo = _dimensoes_reduzidas(w, h, largura_max)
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


# ---------------------------------------------------------------- JPEG via GDI+
class _GUID(ctypes.Structure):
    _fields_ = [("d1", wt.DWORD), ("d2", wt.WORD), ("d3", wt.WORD),
                ("d4", ctypes.c_ubyte * 8)]


def _guid(texto):
    partes = texto.strip("{}").split("-")
    g = _GUID()
    g.d1 = int(partes[0], 16)
    g.d2 = int(partes[1], 16)
    g.d3 = int(partes[2], 16)
    resto = bytes.fromhex(partes[3] + partes[4])
    for i, b in enumerate(resto):
        g.d4[i] = b
    return g


class _EncoderParameter(ctypes.Structure):
    _fields_ = [("guid", _GUID), ("number_of_values", wt.ULONG),
                ("type", wt.ULONG), ("value", ctypes.c_void_p)]


class _EncoderParameters(ctypes.Structure):
    _fields_ = [("count", wt.UINT), ("parameter", _EncoderParameter * 1)]


_GDIP_TOKEN = None


def _gdiplus():
    global _GDIP_TOKEN
    gdip = ctypes.WinDLL("gdiplus", use_last_error=True)
    if _GDIP_TOKEN is None:
        class _StartupInput(ctypes.Structure):
            _fields_ = [("version", wt.UINT), ("debug_callback", ctypes.c_void_p),
                        ("suppress_bg", wt.BOOL), ("suppress_ext", wt.BOOL)]
        entrada = _StartupInput(1, None, False, False)
        token = ctypes.c_size_t(0)
        if gdip.GdiplusStartup(ctypes.byref(token), ctypes.byref(entrada), None) != 0:
            raise OSError("GdiplusStartup falhou")
        _GDIP_TOKEN = token
    return gdip


def jpeg_de_bgra(dados, w, h, largura_max, qualidade=80):
    """Codifica JPEG com GDI+ (redimensiona com bicubico). (bytes, w2, h2)."""
    gdip = _gdiplus()
    ole32 = ctypes.WinDLL("ole32", use_last_error=True)
    w2, h2, _ = _dimensoes_reduzidas(w, h, largura_max)
    buf = (ctypes.c_ubyte * len(dados)).from_buffer_copy(bytes(dados))
    bmp = ctypes.c_void_p()
    # PixelFormat32bppARGB = 0x26200A; memoria BGRA casa com esse formato.
    if gdip.GdipCreateBitmapFromScan0(w, h, w * 4, 0x26200A, buf,
                                      ctypes.byref(bmp)) != 0:
        raise OSError("GdipCreateBitmapFromScan0 falhou")
    bmp_final = bmp
    try:
        if (w2, h2) != (w, h):
            bmp2 = ctypes.c_void_p()
            if gdip.GdipCreateBitmapFromScan0(w2, h2, 0, 0x26200A, None,
                                              ctypes.byref(bmp2)) != 0:
                raise OSError("GdipCreateBitmapFromScan0 (reduzido) falhou")
            grafico = ctypes.c_void_p()
            try:
                if gdip.GdipGetImageGraphicsContext(bmp2, ctypes.byref(grafico)) != 0:
                    raise OSError("GdipGetImageGraphicsContext falhou")
                gdip.GdipSetInterpolationMode(grafico, 7)  # HighQualityBicubic
                if gdip.GdipDrawImageRectI(grafico, bmp, 0, 0, w2, h2) != 0:
                    raise OSError("GdipDrawImageRectI falhou")
            finally:
                if grafico:
                    gdip.GdipDeleteGraphics(grafico)
            bmp_final = bmp2
        stream = ctypes.c_void_p()
        if ole32.CreateStreamOnHGlobal(None, True, ctypes.byref(stream)) != 0:
            raise OSError("CreateStreamOnHGlobal falhou")
        try:
            encoder = _guid("{557cf401-1a04-11d3-9a73-0000f81ef32e}")  # JPEG
            qualidade_v = ctypes.c_ulong(int(qualidade))
            params = _EncoderParameters()
            params.count = 1
            params.parameter[0].guid = _guid(
                "{1d5be4b5-fa4a-452d-9cdd-5db35105e7eb}")  # EncoderQuality
            params.parameter[0].number_of_values = 1
            params.parameter[0].type = 4  # EncoderParameterValueTypeLong
            params.parameter[0].value = ctypes.cast(
                ctypes.byref(qualidade_v), ctypes.c_void_p)
            if gdip.GdipSaveImageToStream(bmp_final, stream,
                                          ctypes.byref(encoder),
                                          ctypes.byref(params)) != 0:
                raise OSError("GdipSaveImageToStream falhou")
            hglobal = ctypes.c_void_p()
            if ole32.GetHGlobalFromStream(stream, ctypes.byref(hglobal)) != 0:
                raise OSError("GetHGlobalFromStream falhou")
            tamanho = kernel32.GlobalSize(hglobal)
            ptr = kernel32.GlobalLock(hglobal)
            try:
                jpeg = ctypes.string_at(ptr, tamanho)
            finally:
                kernel32.GlobalUnlock(hglobal)
            return jpeg, w2, h2
        finally:
            # IStream::Release = 3o metodo da vtable.
            vtable = ctypes.cast(stream, ctypes.POINTER(ctypes.c_void_p))[0]
            release = ctypes.CFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(
                ctypes.cast(vtable, ctypes.POINTER(ctypes.c_void_p))[2])
            release(stream)
    finally:
        if bmp_final is not bmp:
            gdip.GdipDisposeImage(bmp_final)
        gdip.GdipDisposeImage(bmp)


def pasta_capturas():
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    if not os.path.isdir(desktop):
        desktop = os.path.join(os.path.expanduser("~"), "Area de Trabalho")
    pasta = os.path.join(desktop, "Muse")
    os.makedirs(pasta, exist_ok=True)
    return pasta


def _rotacionar_capturas(pasta):
    """Mantem so as CAPTURAS_MAX capturas mais recentes (por data)."""
    try:
        nomes = [n for n in os.listdir(pasta)
                 if n.startswith("captura-")
                 and n.lower().endswith((".png", ".jpg", ".jpeg"))]
        nomes.sort(key=lambda n: os.path.getmtime(os.path.join(pasta, n)))
        for n in nomes[:-CAPTURAS_MAX] if len(nomes) > CAPTURAS_MAX else []:
            try:
                os.remove(os.path.join(pasta, n))
            except OSError:
                pass
    except OSError:
        pass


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


_BOTOES = {
    "esquerdo": (0x0002, 0x0004),
    "direito": (0x0008, 0x0010),
    "meio": (0x0020, 0x0040),
}


def clicar(x, y, botao="esquerdo"):
    mover(x, y)
    time.sleep(0.12)  # regra do Alex: mover ate o elemento antes de clicar
    vezes = 2 if botao == "duplo" else 1
    down, up = _BOTOES.get(botao, _BOTOES["esquerdo"])
    for _ in range(vezes):
        user32.mouse_event(down, 0, 0, 0, None)
        time.sleep(0.05)
        user32.mouse_event(up, 0, 0, 0, None)
        time.sleep(0.09)
    return cursor()


def scroll(x, y, delta=-360, horizontal=False):
    """delta em unidades de roda (120 = 1 clique). Negativo = para baixo."""
    if x is not None and y is not None:
        mover(x, y)
        time.sleep(0.08)
    evento = 0x1000 if horizontal else 0x0800  # HWHEEL / WHEEL
    restante = int(delta)
    while restante:
        passo = max(-480, min(480, restante))
        user32.mouse_event(evento, 0, 0, passo, None)
        restante -= passo
        time.sleep(0.03)
    return cursor()


def arrastar(x1, y1, x2, y2, duracao=0.45, botao="esquerdo"):
    down, up = _BOTOES.get(botao, _BOTOES["esquerdo"])
    mover(x1, y1)
    time.sleep(0.15)
    user32.mouse_event(down, 0, 0, 0, None)
    try:
        passos = max(5, int(float(duracao) / 0.03))
        for i in range(1, passos + 1):
            mover(x1 + (x2 - x1) * i / passos, y1 + (y2 - y1) * i / passos)
            time.sleep(float(duracao) / passos)
    finally:
        user32.mouse_event(up, 0, 0, 0, None)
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
        # Unidades UTF-16 (emoji/caracteres fora do BMP viram par surrogate).
        bruto = ch.encode("utf-16-le", "surrogatepass")
        for i in range(0, len(bruto), 2):
            codigo = bruto[i] | (bruto[i + 1] << 8)
            _enviar_tecla(scan=codigo, flags=KEYEVENTF_UNICODE)
            _enviar_tecla(scan=codigo, flags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP)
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


# ---------------------------------------------------------------- janela focada
class RECT(ctypes.Structure):
    _fields_ = [("left", wt.LONG), ("top", wt.LONG),
                ("right", wt.LONG), ("bottom", wt.LONG)]


def janela_focada():
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return {"ok": True, "janela": None}
    titulo = ctypes.create_unicode_buffer(512)
    user32.GetWindowTextW(hwnd, titulo, 512)
    classe = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, classe, 256)
    rect = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    pid = wt.DWORD(0)
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return {"ok": True, "janela": {
        "titulo": titulo.value, "classe": classe.value, "pid": pid.value,
        "x": rect.left, "y": rect.top,
        "largura": rect.right - rect.left, "altura": rect.bottom - rect.top,
    }}


# ---------------------------------------------------------------- print
def fazer_print(cmd):
    dados, x0, y0, w, h = capturar_bgra()
    regiao = cmd.get("regiao") or {}
    rx = int(regiao.get("x", cmd.get("x", x0))) - x0
    ry = int(regiao.get("y", cmd.get("y", y0))) - y0
    rw = int(regiao.get("largura", cmd.get("largura_regiao", w)))
    rh = int(regiao.get("altura", cmd.get("altura_regiao", h)))
    if cmd.get("cursor") or cmd.get("desenhar_cursor"):
        pos = cursor()
        dados = desenhar_cursor_bgra(dados, w, h, pos["x"] - x0, pos["y"] - y0)
    dados, rw, rh = recortar_bgra(dados, w, h, rx, ry, rw, rh)
    largura = int(cmd.get("largura", LARGURA_PRINT) or 0)
    formato = str(cmd.get("formato", FORMATO_PRINT)).lower()
    qualidade = max(30, min(95, int(cmd.get("qualidade", QUALIDADE_PRINT))))
    imagem = None
    if formato in ("jpeg", "jpg"):
        try:
            imagem, w2, h2 = jpeg_de_bgra(dados, rw, rh, largura, qualidade)
            formato = "jpeg"
        except Exception as e:
            log("print jpeg falhou (%s); usando png" % type(e).__name__)
            imagem = None
    if imagem is None:
        imagem, w2, h2 = png_de_bgra(dados, rw, rh, largura)
        formato = "png"
    b64 = base64.b64encode(imagem).decode()
    resp = {"ok": True, "formato": formato,
            "mime": "image/jpeg" if formato == "jpeg" else "image/png",
            "imagem_base64": b64,
            ("jpeg_base64" if formato == "jpeg" else "png_base64"): b64,
            "largura": w2, "altura": h2,
            "x0": x0 + max(0, rx), "y0": y0 + max(0, ry),
            "tela_largura": w, "tela_altura": h, "bytes": len(imagem)}
    if cmd.get("salvar"):
        pasta = pasta_capturas()
        rot = "".join(c for c in str(cmd.get("rotulo", ""))
                      if c.isalnum() or c in "-_")[:40]
        ext = "jpg" if formato == "jpeg" else "png"
        nome = (time.strftime("captura-%Y%m%d-%H%M%S")
                + "-%03d" % (int(time.time() * 1000) % 1000)
                + ("-" + rot if rot else "") + "." + ext)
        caminho = os.path.join(pasta, nome)
        with open(caminho, "wb") as f:
            f.write(imagem)
        with open(os.path.join(pasta, "ultima-captura." + ext), "wb") as f:
            f.write(imagem)
        _rotacionar_capturas(pasta)
        resp["arquivo"] = caminho
    return resp


# ---------------------------------------------------------------- comandos
def executar(cmd):
    acao = str(cmd.get("acao", "")).lower()
    inicio = time.time()
    with _LOCK:
        resultado = _executar(cmd, acao)
    # Log so com acao/duracao/ok: nunca texto, senha, token ou imagem.
    log("acao=%s ok=%s ms=%d" % (acao or "?", bool(resultado.get("ok")),
                                 int((time.time() - inicio) * 1000)))
    return resultado


def _executar(cmd, acao):
    if acao == "status":
        x, y, w, h = tela_virtual()
        return {"ok": True, "versao": VERSAO,
                "maquina": os.environ.get("COMPUTERNAME", ""),
                "tela": {"x0": x, "y0": y, "largura": w, "altura": h},
                "cursor": cursor(), "agente": "olho_mouse.py",
                "uptime_s": int(time.time() - INICIO),
                "formato_print": FORMATO_PRINT, "capturas_max": CAPTURAS_MAX,
                "janela": janela_focada().get("janela")}
    if acao == "cursor":
        return {"ok": True, "cursor": cursor()}
    if acao in ("print", "zoom"):
        return fazer_print(cmd)
    if acao == "mover":
        return {"ok": True, "cursor": mover(cmd["x"], cmd["y"])}
    if acao == "clicar":
        return {"ok": True, "cursor": clicar(cmd["x"], cmd["y"],
                                             str(cmd.get("botao", "esquerdo")))}
    if acao == "scroll":
        return {"ok": True, "cursor": scroll(
            cmd.get("x"), cmd.get("y"),
            int(cmd.get("delta", -360)), bool(cmd.get("horizontal")))}
    if acao == "arrastar":
        return {"ok": True, "cursor": arrastar(
            int(cmd["x1"]), int(cmd["y1"]), int(cmd["x2"]), int(cmd["y2"]),
            float(cmd.get("duracao", 0.45)),
            str(cmd.get("botao", "esquerdo")))}
    if acao == "esperar":
        segundos = float(cmd.get("segundos", cmd.get("ms", 500) / 1000.0))
        segundos = max(0.0, min(30.0, segundos))
        time.sleep(segundos)
        return {"ok": True, "esperou_s": segundos}
    if acao in ("janela", "janela_focada"):
        return janela_focada()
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
        recebido = self.headers.get("X-Token", "")
        return bool(TOKEN) and hmac.compare_digest(recebido, TOKEN)

    def do_GET(self):
        if not self._autorizado():
            return self._json({"ok": False, "erro": "token invalido"}, 401)
        rota = urllib.parse.urlparse(self.path)
        if rota.path.rstrip("/") in ("", "/status"):
            return self._json(executar({"acao": "status"}))
        if rota.path.rstrip("/") == "/print":
            params = urllib.parse.parse_qs(rota.query)
            cmd = {"acao": "print", "salvar": False}
            if "formato" in params:
                cmd["formato"] = params["formato"][0]
            if "largura" in params:
                cmd["largura"] = int(params["largura"][0])
            r = executar(cmd)
            imagem = base64.b64decode(r["imagem_base64"])
            self.send_response(200)
            self.send_header("Content-Type", r["mime"])
            self.send_header("X-Tela-Largura", str(r["tela_largura"]))
            self.send_header("X-Tela-Altura", str(r["tela_altura"]))
            self.send_header("Content-Length", str(len(imagem)))
            self.end_headers()
            self.wfile.write(imagem)
            return
        return self._json({"ok": False, "erro": "rota desconhecida"}, 404)

    def do_POST(self):
        if not self._autorizado():
            return self._json({"ok": False, "erro": "token invalido"}, 401)
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            if tamanho > 1024 * 1024:
                return self._json({"ok": False, "erro": "corpo grande demais"}, 413)
            cmd = json.loads(self.rfile.read(tamanho) or b"{}")
            return self._json(executar(cmd))
        except Exception as e:  # nao vaza segredo: so a mensagem do erro
            return self._json({"ok": False, "erro": str(e)}, 400)


# ---------------------------------------------------------------- relay (poll de saida)
def _relay_req(metodo, caminho, payload=None, timeout=None):
    req = urllib.request.Request(
        RELAY + caminho, method=metodo,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"X-Token": TOKEN, "Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0 OlhoMousePython/" + VERSAO})
    with urllib.request.urlopen(req, timeout=timeout or RELAY_TIMEOUT) as r:
        corpo = r.read()
        return json.loads(corpo) if corpo else {}


def _post_resultado(cmd_id, resultado):
    """POST /resultado com retry (3x, backoff). Retorna True se entregou."""
    espera = 0.5
    for tentativa in range(3):
        try:
            _relay_req("POST", "/resultado",
                       {"id": cmd_id, "resultado": resultado})
            return True
        except Exception as e:
            log("relay resultado tentativa %d falhou: %s"
                % (tentativa + 1, type(e).__name__))
            if tentativa < 2:
                time.sleep(espera + random.uniform(0, 0.3))
                espera *= 2
    return False


def loop_relay():
    backoff = 1.0
    while True:
        try:
            cmd = _relay_req("GET", "/comando")
            backoff = 1.0
            if cmd and cmd.get("id") and cmd.get("acao"):
                # Print pelo relay so salva se o comando pedir salvar:true
                # (salvar:false e a ausencia de "salvar" nao salvam), a menos
                # que o config ligue salvar_print_relay.
                if (str(cmd.get("acao", "")).lower() in ("print", "zoom")
                        and "salvar" not in cmd and SALVAR_PRINT_RELAY):
                    cmd["salvar"] = True
                try:
                    resultado = executar(cmd)
                except Exception as e:
                    resultado = {"ok": False, "erro": str(e)}
                _post_resultado(cmd["id"], resultado)
            else:
                time.sleep(POLL_INTERVALO)
        except Exception as e:
            log("relay poll falhou: %s; backoff %.0fs"
                % (type(e).__name__, backoff))
            time.sleep(backoff + random.uniform(0, 0.5))
            backoff = min(30.0, backoff * 2)


def _sem_janela():
    # Nao abre janela de console para netstat/taskkill (Windows).
    return getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _pids_na_porta(porta):
    """PIDs em LISTENING em 127.0.0.1:porta (via netstat -ano)."""
    try:
        saida = subprocess.run(
            ["netstat", "-ano", "-p", "TCP"],
            capture_output=True, text=True, errors="ignore", timeout=10,
            creationflags=_sem_janela()).stdout
    except Exception as e:
        log("netstat falhou: %s" % type(e).__name__)
        return []
    alvo = "127.0.0.1:%d" % porta
    pids = []
    for linha in saida.splitlines():
        partes = linha.split()
        # TCP  127.0.0.1:47951  0.0.0.0:0  LISTENING  1234
        if (len(partes) >= 5 and partes[0].upper() == "TCP"
                and partes[1] == alvo
                and partes[3].upper() == "LISTENING"):
            try:
                pid = int(partes[4])
            except ValueError:
                continue
            if pid > 4 and pid != os.getpid() and pid not in pids:
                pids.append(pid)
    return pids


def _matar_processo_da_porta(porta):
    """Encerra SO o(s) processo(s) dono(s) da porta e aguarda liberar.

    Pedido do Alex (18/12/2026): se ja existir processo na porta, mata e
    inicia o codigo. Nunca encerra o proprio PID. Log sem segredos.
    Retorna True se matou alguem.
    """
    pids = _pids_na_porta(porta)
    if not pids:
        log("porta %d ocupada, mas netstat nao achou o PID dono" % porta)
        return False
    matou = False
    for pid in pids:
        try:
            r = subprocess.run(
                ["taskkill", "/PID", str(pid), "/F"],
                capture_output=True, text=True, errors="ignore", timeout=10,
                creationflags=_sem_janela())
            if r.returncode == 0:
                matou = True
                log("porta %d: processo antigo encerrado (pid %d)"
                    % (porta, pid))
                print("Porta %d ocupada: processo antigo (pid %d) "
                      "encerrado." % (porta, pid))
            else:
                log("porta %d: taskkill pid %d retornou %d"
                    % (porta, pid, r.returncode))
        except Exception as e:
            log("porta %d: taskkill pid %d falhou: %s"
                % (porta, pid, type(e).__name__))
    if matou:
        # Aguarda a porta liberar (ate ~5s) antes de tentar subir.
        for _ in range(20):
            if not _pids_na_porta(porta):
                break
            time.sleep(0.25)
    return matou


def servir():
    # Uma instancia so: no Windows o SO_REUSEADDR deixa duas copias ouvirem a
    # mesma porta e as duas pegarem o mesmo comando do relay (texto duplicado).
    # Se a porta estiver ocupada (instancia antiga), encerra o processo
    # dono dela e sobe esta (pedido do Alex, 18/12/2026).
    class Servidor(ThreadingHTTPServer):
        allow_reuse_address = False
        daemon_threads = True
    srv = None
    for tentativa in range(10):
        try:
            srv = Servidor(("127.0.0.1", PORTA), Handler)
            break
        except OSError:
            if tentativa == 0 and MATAR_PROCESSO_PORTA:
                _matar_processo_da_porta(PORTA)
            if tentativa == 9:
                print("Porta %d continua ocupada; nao consegui subir."
                      % PORTA)
                log("porta %d continua ocupada apos matar/tentar; saindo"
                    % PORTA)
                return
            time.sleep(0.5)
    if RELAY:
        threading.Thread(target=loop_relay, daemon=True).start()
        print("Relay: %s (poll %ss)" % (RELAY, POLL_INTERVALO))
    print("OlhoMouse Python v%s em http://127.0.0.1:%d (so local)"
          % (VERSAO, PORTA))
    log("agente v%s iniciado (porta %d, relay %s)"
        % (VERSAO, PORTA, "sim" if RELAY else "nao"))
    srv.serve_forever()


# ---------------------------------------------------------------- CLI local
def cli(argv):
    if not argv:
        servir()
        return
    acao = argv[0].lower()
    if acao == "print":
        resto = [a for a in argv[1:] if a != "--png"]
        cmd = {"acao": "print", "salvar": not resto}
        if "--png" in argv:
            cmd["formato"] = "png"
        r = executar(cmd)
        if resto:
            with open(resto[0], "wb") as f:
                f.write(base64.b64decode(r.pop("imagem_base64")))
            r.pop("jpeg_base64", None)
            r.pop("png_base64", None)
            r["arquivo"] = resto[0]
        else:
            r.pop("imagem_base64", None)
            r.pop("jpeg_base64", None)
            r.pop("png_base64", None)
        print(json.dumps(r, ensure_ascii=False))
    elif acao in ("mover", "clicar"):
        cmd = {"acao": acao, "x": int(argv[1]), "y": int(argv[2])}
        if acao == "clicar" and len(argv) > 3:
            cmd["botao"] = argv[3]
        print(json.dumps(executar(cmd), ensure_ascii=False))
    elif acao == "scroll":
        print(json.dumps(executar({"acao": "scroll", "x": int(argv[1]),
                                   "y": int(argv[2]),
                                   "delta": int(argv[3])}),
                         ensure_ascii=False))
    elif acao == "arrastar":
        print(json.dumps(executar({"acao": "arrastar",
                                   "x1": int(argv[1]), "y1": int(argv[2]),
                                   "x2": int(argv[3]), "y2": int(argv[4])}),
                         ensure_ascii=False))
    elif acao == "digitar":
        print(json.dumps(executar({"acao": "digitar", "texto": " ".join(argv[1:])})))
    elif acao == "tecla":
        print(json.dumps(executar({"acao": "tecla", "tecla": argv[1]})))
    elif acao in ("status", "cursor", "janela"):
        print(json.dumps(executar({"acao": acao}), ensure_ascii=False))
    else:
        print(__doc__)
        raise SystemExit(2)


if __name__ == "__main__":
    cli(sys.argv[1:])
