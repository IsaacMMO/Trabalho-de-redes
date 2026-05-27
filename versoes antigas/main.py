from http.server import HTTPServer, BaseHTTPRequestHandler
import socket
import threading
import time
from datetime import datetime
from site_template.site import gerar_html
# Configurações
IP_SERVIDOR = '0.0.0.0' # Ouve em todas as placas de rede
PORTA_UDP = 5001
PORTA_HTTP = 5000
# 1. CLASSE DO SERVIDOR HTTP (DASHBOARD)
class MeuServidor(BaseHTTPRequestHandler):
    def do_GET(self):
        html = gerar_html()
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))

    def log_message(self, format, *args):
        pass

# 2. FUNÇÃO PARA TRATAR UDP (RFID)
def servidor_udp():
    # Cria o socket UDP
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((IP_SERVIDOR, PORTA_UDP))
        print(f"[*] Servidor UDP pronto na porta {PORTA_UDP}...")
        while True:
            try:
                data, addr = s.recvfrom(1024)
                mensagem_vinda_do_esp = data.decode().strip()
                
                # Gera o timestamp
                agora = datetime.now().strftime('%H:%M:%S')
                
                # Monta a linha do log
                linha_log = f"[{agora}] ORIGEM: {addr[0]} | MSG: {mensagem_vinda_do_esp}"
                print(f"[UDP] {linha_log}")
                
                # PERSISTÊNCIA REAL-TIME
                with open("log_telemetria.txt", "a", encoding="utf-8") as f:
                    f.write(linha_log + "\n")
                    f.flush()  # <--- ISSO AQUI FAZ A TELEMETRIA SUBIR NA HORA
            
            except Exception as e:
                print(f"[ERRO] Falha ao processar pacote: {e}")
