import json
import os
import unicodedata
from datetime import datetime, timezone, timedelta
import urllib.request

API_FOOTBALL_KEY = os.environ.get("API_FOOTBALL_KEY")
FOOTBALL_DATA_KEY = os.environ.get("FOOTBALL_DATA_KEY")

TEMPORADA_HISTORICO = "2024"  # Liberada no plano gratuito da API-Football

LIGAS_API_FOOTBALL = {
    71: "Brasileirão Série A",
    72: "Brasileirão Série B",
    73: "Copa do Brasil",
}

COMPETICOES_FOOTBALL_DATA = {
    "BSA": "Brasileirão Série A",
    "CLI": "Copa Libertadores",
}

# Mapeia nomes normalizados da football-data.org para os id_api_jogos do config_clubes.json
MAPA_TIMES_ID = {
    "athletico paranaense": "134",
    "atletico mineiro": "1062",
    "bahia": "118",
    "red bull bragantino": "794",
    "bragantino": "794",
    "corinthians": "131",
    "coritiba": "147",
    "cruzeiro": "135",
    "flamengo": "127",
    "fluminense": "124",
    "fortaleza": "154",
    "gremio": "130",
    "internacional": "119",
    "juventude": "152",
    "mirassol": "7848",
    "novorizontino": "10018",
    "palmeiras": "121",
    "santos": "128",
    "sao paulo": "126",
    "vasco da gama": "133",
    "vasco": "133",
    "vila nova": "149",
    "vitoria": "136",
}

def normalizar_texto(texto):
    if not texto:
        return ""
    nfkd = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()

def resolver_id_clube(nome_time, id_fallback):
    nome_norm = normalizar_texto(nome_time)
    for chave, id_padrao in MAPA_TIMES_ID.items():
        if chave in nome_norm:
            return id_padrao
    return str(id_fallback)

def buscar_api_football(league_id):
    if not API_FOOTBALL_KEY:
        return []
    dominio = "v3.football.api-sports.io"
    caminho = f"/fixtures?league={league_id}&season={TEMPORADA_HISTORICO}&timezone=America/Sao_Paulo"
    url = f"https://{dominio}{caminho}"
    req = urllib.request.Request(
        url,
        headers={"x-apisports-key": API_FOOTBALL_KEY, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        if data.get("errors"):
            print(f"Aviso API-Football (liga {league_id}): {data['errors']}")
        return data.get("response", [])


def buscar_football_data(codigo_comp):
    if not FOOTBALL_DATA_KEY:
        return []
    dominio = "api.football-data.org"
    caminho = f"/v4/competitions/{codigo_comp}/matches"
    url = f"https://{dominio}{caminho}"
    req = urllib.request.Request(
        url,
        headers={"X-Auth-Token": FOOTBALL_DATA_KEY, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data.get("matches", [])

def converter_iso_brasilia(utc_iso):
    dt_utc = datetime.fromisoformat(utc_iso.replace("Z", "+00:00"))
    fuso_br = timezone(timedelta(hours=-3))
    dt_br = dt_utc.astimezone(fuso_br)
    return dt_br.isoformat(), int(dt_utc.timestamp())

def processar():
    jogos_por_time = {}
    total_jogos = 0

    # 1. Histórico via API-Football
    for league_id, nome_liga in LIGAS_API_FOOTBALL.items():
        print(f"[API-Football] Buscando histórico {TEMPORADA_HISTORICO}: {nome_liga}...")
        for item in buscar_api_football(league_id):
            fixture = item["fixture"]
            teams = item["teams"]
            goals = item["goals"]
            status_curto = fixture["status"]["short"]

            home_id = str(teams["home"]["id"])
            away_id = str(teams["away"]["id"])

            registro = {
                "fixture_id": fixture["id"],
                "fonte": "api-football",
                "competicao": nome_liga,
                "data_iso": fixture["date"],
                "timestamp": fixture["timestamp"],
                "estadio": fixture["venue"]["name"],
                "status": status_curto,
                "encerrado": status_curto in ("FT", "AET", "PEN"),
                "mandante": {
                    "id": home_id,
                    "nome": teams["home"]["name"],
                    "logo": teams["home"]["logo"],
                    "gols": goals["home"],
                },
                "visitante": {
                    "id": away_id,
                    "nome": teams["away"]["name"],
                    "logo": teams["away"]["logo"],
                    "gols": goals["away"],
                },
            }

            jogos_por_time.setdefault(home_id, []).append(registro)
            jogos_por_time.setdefault(away_id, []).append(registro)
            total_jogos += 1

    # 2. Temporada Atual via football-data.org
    for codigo, nome_comp in COMPETICOES_FOOTBALL_DATA.items():
        print(f"[football-data.org] Buscando temporada atual: {nome_comp} ({codigo})...")
        try:
            partidas = buscar_football_data(codigo)
        except Exception as e:
            print(f"Erro ao buscar {codigo}: {e}")
            continue

        for m in partidas:
            home = m.get("homeTeam", {})
            away = m.get("awayTeam", {})
            if not home.get("name") or not away.get("name"):
                continue

            home_id = resolver_id_clube(home["name"], home.get("id", "0"))
            away_id = resolver_id_clube(away["name"], away.get("id", "0"))
            data_iso, ts = converter_iso_brasilia(m["utcDate"])
            status_fd = m.get("status", "SCHEDULED")
            placar = m.get("score", {}).get("fullTime", {})

            registro = {
                "fixture_id": m["id"],
                "fonte": "football-data",
                "competicao": nome_comp,
                "data_iso": data_iso,
                "timestamp": ts,
                "estadio": m.get("venue"),
                "status": "FT" if status_fd == "FINISHED" else "NS",
                "encerrado": status_fd == "FINISHED",
                "mandante": {
                    "id": home_id,
                    "nome": home.get("shortName") or home["name"],
                    "logo": home.get("crest", ""),
                    "gols": placar.get("home"),
                },
                "visitante": {
                    "id": away_id,
                    "nome": away.get("shortName") or away["name"],
                    "logo": away.get("crest", ""),
                    "gols": placar.get("away"),
                },
            }

            jogos_por_time.setdefault(home_id, []).append(registro)
            jogos_por_time.setdefault(away_id, []).append(registro)
            total_jogos += 1

    # Ordena cronologicamente os jogos de cada clube
    for team_id in jogos_por_time:
        jogos_por_time[team_id].sort(key=lambda x: x["timestamp"])

    saida = {
        "atualizado_em_utc": datetime.now(timezone.utc).isoformat(),
        "total_jogos": total_jogos,
        "clubes": jogos_por_time,
    }

    with open("jogos.json", "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=2)

    print(f"Concluído! {total_jogos} jogos consolidados em jogos.json.")

if __name__ == "__main__":
    processar()
