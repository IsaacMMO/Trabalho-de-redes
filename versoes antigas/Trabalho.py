import socket
import threading
import time

# Configurações de Rede
IP_SERVIDOR = '0.0.0.0' # Ouve em todas as interfaces
PORTA_TCP = 5000         # Para comandos críticos e login
PORTA_UDP = 5001         # Para telemetria RFID em tempo real

# 1. FUNÇÃO PARA TRATAR TCP (Conexão Segura/Controle)
def servidor_tcp():
    # Cria o socket TCP [cite: 8, 27]
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((IP_SERVIDOR, PORTA_TCP))
        s.listen()
        print(f"[*] Servidor TCP aguardando na porta {PORTA_TCP}...")
        
        while True:
            conn, addr = s.accept()
            with conn:
                print(f"[TCP] Conectado por {addr}")
                data = conn.recv(1024).decode()
                if data:
                    # Exemplo de Protocolo: REG|USER|PASS [cite: 9, 28]
                    print(f"[TCP] Recebido: {data}")
                    conn.sendall(b"ACK|ACESSO_PERMITIDO") # Resposta do Protocolo [cite: 40]

# 2. FUNÇÃO PARA TRATAR UDP (Telemetria Rápida/RFID)
def servidor_udp():
    # Cria o socket UDP
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((IP_SERVIDOR, PORTA_UDP))
        print(f"[*] Servidor UDP aguardando na porta {PORTA_UDP}...")
        
        while True:
            data, addr = s.recvfrom(1024)
            mensagem_bruta = data.decode()
            
            # 1. PARSING DO PROTOCOLO (Separa DATA do ID)
            # Se o ESP manda "DATA|ABCD123", partes[1] será "ABCD123"
            partes = mensagem_bruta.split('|')
            
            if len(partes) > 1 and partes[0] == "DATA":
                tag_id = partes[1]
                timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
                
                print(f"[UDP] TAG detectada: {tag_id} | Origem: {addr[0]}")
                
                # 2. PERSISTÊNCIA ORGANIZADA (Requisito 6 do PDF)
                # Salvando em formato CSV-like para facilitar a leitura depois
                with open("log_telemetria.txt", "a") as f:
                    f.write(f"{timestamp};{tag_id};{addr[0]}\n")
            else:
                print(f"[UDP] Mensagem fora do padrão: {mensagem_bruta}")

# Inicia ambos os servidores em threads separadas para rodarem juntos
threading.Thread(target=servidor_tcp, daemon=True).start()
servidor_udp()