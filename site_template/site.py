from datetime import datetime
PORTA_UDP = 5001

# ── HTML do dashboard ─────────────────────────────────────
HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta http-equiv="refresh" content="5">
  <title>Telemetria RFID - Redes</title>
  <link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Exo+2:wght@300;600;800&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #080c14;
      --panel: #0d1520;
      --border: #1a2f4a;
      --accent: #00d4ff;
      --accent2: #00ff9d;
      --danger: #ff4060;
      --text: #c8dff0;
      --muted: #4a6a85;
      --glow: 0 0 20px rgba(0,212,255,0.3);
    }
 
    * { box-sizing: border-box; margin: 0; padding: 0; }
 
    body {
      background: var(--bg);
      color: var(--text);
      font-family: 'Exo 2', sans-serif;
      min-height: 100vh;
      padding: 24px;
      background-image:
        radial-gradient(ellipse at 20% 20%, rgba(0,212,255,0.04) 0%, transparent 60%),
        radial-gradient(ellipse at 80% 80%, rgba(0,255,157,0.03) 0%, transparent 60%);
    }
 
    header {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 32px;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border);
    }
 
    .logo {
      width: 44px; height: 44px;
      border: 2px solid var(--accent);
      border-radius: 10px;
      display: flex; align-items: center; justify-content: center;
      font-size: 20px;
      box-shadow: var(--glow);
    }
 
    h1 {
      font-size: 22px;
      font-weight: 800;
      letter-spacing: 2px;
      text-transform: uppercase;
      color: #fff;
    }
 
    h1 span { color: var(--accent); }
 
    .live-dot {
      margin-left: auto;
      display: flex; align-items: center; gap: 8px;
      font-size: 11px; letter-spacing: 1px;
      color: var(--accent2); text-transform: uppercase;
    }
 
    .dot {
      width: 8px; height: 8px;
      background: var(--accent2);
      border-radius: 50%;
      animation: pulse 1.5s ease-in-out infinite;
    }
 
    @keyframes pulse {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.4; transform: scale(0.8); }
    }
 
    .stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
      gap: 16px;
      margin-bottom: 28px;
    }
 
    .stat-card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      position: relative;
      overflow: hidden;
    }
 
    .stat-card::before {
      content: '';
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 2px;
      background: linear-gradient(90deg, var(--accent), var(--accent2));
    }
 
    .stat-label {
      font-size: 10px;
      letter-spacing: 2px;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 8px;
    }
 
    .stat-value {
      font-family: 'Share Tech Mono', monospace;
      font-size: 28px;
      color: var(--accent);
      font-weight: bold;
    }
 
    .stat-value.green { color: var(--accent2); }
    .stat-value.red { color: var(--danger); }
 
    .panel {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
    }
 
    .panel-header {
      padding: 14px 20px;
      border-bottom: 1px solid var(--border);
      display: flex; align-items: center; gap: 10px;
      font-size: 11px; letter-spacing: 2px;
      text-transform: uppercase; color: var(--muted);
    }
 
    .panel-header span { color: var(--accent); font-size: 14px; }
 
    table {
      width: 100%;
      border-collapse: collapse;
    }
 
    thead th {
      padding: 10px 20px;
      text-align: left;
      font-size: 10px;
      letter-spacing: 2px;
      text-transform: uppercase;
      color: var(--muted);
      background: rgba(0,212,255,0.03);
      border-bottom: 1px solid var(--border);
    }
 
    tbody tr {
      border-bottom: 1px solid rgba(26,47,74,0.5);
      transition: background 0.2s;
    }
 
    tbody tr:hover { background: rgba(0,212,255,0.04); }
    tbody tr:last-child { border-bottom: none; }
 
    tbody td {
      padding: 12px 20px;
      font-family: 'Share Tech Mono', monospace;
      font-size: 13px;
    }
 
    .td-time { color: var(--muted); }
    .td-origin { color: var(--accent2); }
    .td-tag {
      color: var(--accent);
      background: rgba(0,212,255,0.06);
      border-radius: 6px;
      padding: 4px 10px;
      font-weight: bold;
      letter-spacing: 1px;
    }
    .td-proto {
      color: var(--muted);
      font-size: 11px;
      letter-spacing: 1px;
    }
 
    .empty {
      padding: 48px;
      text-align: center;
      color: var(--muted);
      font-size: 13px;
      letter-spacing: 1px;
    }
 
    footer {
      margin-top: 20px;
      text-align: center;
      font-size: 10px;
      color: var(--muted);
      letter-spacing: 1px;
    }
  </style>
</head>
<body>
 
<header>
  <div class="logo">📡</div>
  <div>
    <h1>RFID <span>Telemetria</span> Itaquera</h1>
    <div style="font-size:11px; color:var(--muted); margin-top:2px; letter-spacing:1px;">ESP32 · UDP · {porta}</div>
  </div>
  <div class="live-dot">
    <div class="dot"></div>
    Ao vivo · atualiza em 5s
  </div>
  <a href="/limpar" onclick="return confirm('Limpar toda a telemetria?')"
   style="margin-left:16px; padding: 8px 16px; background: transparent;
          border: 1px solid var(--danger); color: var(--danger);
          border-radius: 8px; text-decoration: none; font-size: 11px;
          letter-spacing: 1px; text-transform: uppercase;
          font-family: 'Exo 2', sans-serif; cursor: pointer;
          transition: all 0.2s;">
  🗑 Limpar Log
</a>
</header>
 
<div class="stats">
  <div class="stats-card"> <div class="stat-label">Total de Leituras</div>
    <div class="stat-value">{total}</div>
  </div>
  <div class="stat-card">
    <div class="stat-label">Tags Únicas</div>
    <div class="stat-value green">{unicas}</div>
  </div>
  <div class="stat-card">
    <div class="stat-label">Última Leitura</div>
    <div class="stat-value" style="font-size:18px; color:#fff">{ultima}</div>
  </div>
  <div class="stat-card">
    <div class="stat-label">Servidor UDP</div>
    <div class="stat-value green" style="font-size:16px">ONLINE</div>
  </div>
</div>
 
<div class="panel">
  <div class="panel-header">
    <span>▤</span> Log de Leituras
  </div>
  {tabela}
</div>
 
<footer>AUTO-REFRESH · 5s · {agora}</footer>
 
</body>
</html>"""

def gerar_html():
    """Lê o log e monta o HTML do dashboard."""
    try:
        with open("log_telemetria.txt", "r", encoding="utf-8") as f:
            linhas = f.readlines()
    except FileNotFoundError:
        linhas = []
 
    # Estatísticas
    total = len(linhas)
    tags_unicas = set()
    ultima = "—"
    rows = ""
 
    for linha in reversed(linhas):  # mais recente primeiro
        # Formato: [HH:MM:SS] ORIGEM: x.x.x.x | MSG: DATA|TAG
        try:
            hora = linha.split(']')[0].replace('[', '').strip()
            origem = linha.split('ORIGEM:')[1].split('|')[0].strip()
            msg = linha.split('MSG:')[1].strip()
            tag = msg.replace('DATA|', '')
            tags_unicas.add(tag)
            if ultima == "—":
                ultima = hora
 
            rows += f"""
            <tr>
              <td class="td-time">{hora}</td>
              <td class="td-origin">{origem}</td>
              <td><span class="td-tag">{tag}</span></td>
              <td class="td-proto">UDP · DATA</td>
            </tr>"""
        except Exception:
            continue
 
    if not rows:
        tabela = '<div class="empty">Nenhuma leitura registrada ainda.</div>'
    else:
        tabela = f"""
        <table>
          <thead>
            <tr>
              <th>Hora</th>
              <th>Origem</th>
              <th>Tag RFID</th>
              <th>Protocolo</th>
            </tr>
          </thead>
          <tbody>{rows}</tbody>
        </table>"""
 
    agora = datetime.now().strftime('%d/%m/%Y %H:%M:%S')


    return(HTML
        .replace("{porta}", str(PORTA_UDP))
        .replace("{total}", str(total))
        .replace("{unicas}", str(len(tags_unicas)))
        .replace("{ultima}", ultima)
        .replace("{tabela}", tabela)
        .replace("{agora}", agora))
