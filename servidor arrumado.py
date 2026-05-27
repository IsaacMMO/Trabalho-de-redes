from http.server import HTTPServer, BaseHTTPRequestHandler
import socket
import threading
import base64
import json
import time
from datetime import datetime
from site_template.site import gerar_html
from socketserver import ThreadingMixIn


IP_SERVIDOR  = '0.0.0.0'
PORTA_HTTP   = 5000
PORTA_UDP    = 5001

# ── Métricas globais (thread-safe com lock) ───────────────
metricas_lock = threading.Lock()
metricas = {
    "total_pacotes":    0,
    "total_bytes_rx":   0,   # bytes recebidos (ESP32 → servidor)
    "total_bytes_tx":   0,   # bytes enviados  (ACK servidor → ESP32)
    "inicio":           None, # datetime do primeiro pacote
    "ultimo":           None, # datetime do último pacote
}

# ──────────────  (Basic Auth) ──────────────────────────────
USUARIO = "admin"
SENHA   = "rfid1234"
CREDENCIAL_CORRETA = base64.b64encode(f"{USUARIO}:{SENHA}".encode()).decode()


def checar_auth(handler):
    """Retorna True se a requisição tem credenciais válidas."""
    auth = handler.headers.get("Authorization", "")
    if auth.startswith("Basic "):
        token = auth.split(" ", 1)[1]
        return token == CREDENCIAL_CORRETA
    return False

class ServidorThreaded(ThreadingMixIn, HTTPServer):
    daemon_threads = True

def pedir_auth(handler):
    """Envia resposta 401 que faz o browser abrir a janela de login."""
    handler.send_response(401)
    handler.send_header("WWW-Authenticate", 'Basic realm="Telemetria RFID"')
    handler.send_header("Content-Type", "text/plain; charset=utf-8")
    handler.end_headers()
    handler.wfile.write(b"Acesso negado. Credenciais invalidas.")


# ── Handler HTTP ──────────────────────────────────────────
class MeuServidor(BaseHTTPRequestHandler):

    def do_GET(self):
        # 1. Verifica autenticação em TODAS as rotas
        if not checar_auth(self):
            pedir_auth(self)
            return

        # 2. Rota: limpar log
        if self.path == '/limpar':
            open("log_telemetria.txt", "w").close()
            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()
            return

        # 3. Rota: métricas de rede (JSON)
        if self.path == '/metricas':
            with metricas_lock:
                m = dict(metricas)

            agora = datetime.now()
            if m["inicio"] and m["total_pacotes"] > 0:
                duracao_s = (agora - m["inicio"]).total_seconds()
                duracao_s = max(duracao_s, 0.001)  # evita divisão por zero
                throughput_rx = m["total_bytes_rx"] / duracao_s   # bytes/s
                throughput_tx = m["total_bytes_tx"] / duracao_s
                pps = m["total_pacotes"] / duracao_s              # pacotes/s
            else:
                duracao_s = throughput_rx = throughput_tx = pps = 0

            resposta = {
                "total_pacotes":       m["total_pacotes"],
                "total_bytes_rx":      m["total_bytes_rx"],
                "total_bytes_tx":      m["total_bytes_tx"],
                "duracao_segundos":    round(duracao_s, 1),
                "throughput_rx_bps":   round(throughput_rx, 2),
                "throughput_tx_bps":   round(throughput_tx, 2),
                "pacotes_por_segundo": round(pps, 4),
                "inicio":   m["inicio"].strftime('%H:%M:%S') if m["inicio"] else "—",
                "ultimo":   m["ultimo"].strftime('%H:%M:%S') if m["ultimo"] else "—",
            }
            corpo = json.dumps(resposta, ensure_ascii=False, indent=2).encode('utf-8')
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(corpo)
            return

        html = gerar_html()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))

    def log_message(self, format, *args):
        pass  # silencia os logs do HTTPServer no terminal


def servidor_udp():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((IP_SERVIDOR, PORTA_UDP))
        print(f"[*] UDP aguardando na porta {PORTA_UDP}...")

        while True:
            data, addr = s.recvfrom(1024)
            mensagem = data.decode()
            agora = datetime.now().strftime('%H:%M:%S')

            #gravar log
            linha_log = f"[{agora}] ORIGEM: {addr[0]} | MSG: {mensagem}"
            print(f"[UDP] {linha_log}")
            with open("log_telemetria.txt", "a") as f:
                f.write(linha_log + "\n")

            #RTT
            resposta = f"ACK|{agora}|{mensagem}".encode()
            s.sendto(resposta, addr)

            with metricas_lock:
                metricas["total_pacotes"] += 1
                metricas["total_bytes_rx"] += len(data)
                metricas["total_bytes_tx"] += len(resposta)
                if metricas["inicio"] is None:
                    metricas["inicio"] = datetime.now()
                metricas["ultimo"] = datetime.now()


if __name__ == "__main__":
    threading.Thread(target=servidor_udp, daemon=True).start()

    print(f"[*] HTTP rodando em http://0.0.0.0:{PORTA_HTTP}")
    print(f"[*] Login → usuario: '{USUARIO}'  senha: '{SENHA}'")

    httpd = ServidorThreaded(("0.0.0.0", PORTA_HTTP), MeuServidor)
    httpd.serve_forever()
