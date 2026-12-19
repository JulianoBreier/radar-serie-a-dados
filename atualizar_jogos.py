import json
import os
from datetime import datetime, timezone
import urllib.request

API_KEY = os.environ.get("API_FOOTBALL_KEY")
TEMPORADA = "2026"

LIGAS = {
    71: "Brasileirão Série A",
    72: "Brasileirão Série B",
    73: "Copa do Brasil",
}

def buscar_jogos_liga(league_id):
    dominio = "v3.football.api-sports.io"
    caminho = f"/fixtures?league={league_id}&season={TEMPORADA}&timezone=America/Sao_Paulo"
    url = f"https://{dominio}{caminho}"
    req = urllib.request.Request(
        url,
        headers={
            "x-apisports-key": API_KEY,
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))
        return data.get("response", [])


def processar():
    if not API_KEY:
        raise ValueError("Variável de ambiente API_FOOTBALL_KEY não definida.")

    jogos_por_time = {}
    total_jogos = 0

    for league_id, nome_liga in LIGAS.items():
        print(f"Buscando {nome_liga} (ID {league_id})...")
        fixtures = buscar_jogos_liga(league_id)

        for item in fixtures:
            fixture = item["fixture"]
            teams = item["teams"]
            goals = item["goals"]

            status_curto = fixture["status"]["short"]
            encerrado = status_curto in ("FT", "AET", "PEN")

            registro = {
                "fixture_id": fixture["id"],
                "competicao": nome_liga,
                "data_iso": fixture["date"],
                "timestamp": fixture["timestamp"],
                "estadio": fixture["venue"]["name"],
                "status": status_curto,
                "encerrado": encerrado,
                "mandante": {
                    "id": str(teams["home"]["id"]),
                    "nome": teams["home"]["name"],
                    "logo": teams["home"]["logo"],
                    "gols": goals["home"],
                },
                "visitante": {
                    "id": str(teams["away"]["id"]),
                    "nome": teams["away"]["name"],
                    "logo": teams["away"]["logo"],
                    "gols": goals["away"],
                },
            }

            for lado in ("home", "away"):
                team_id = str(teams[lado]["id"])
                jogos_por_time.setdefault(team_id, []).append(registro)

            total_jogos += 1

    for team_id in jogos_por_time:
        jogos_por_time[team_id].sort(key=lambda x: x["timestamp"])

    saida = {
        "atualizado_em_utc": datetime.now(timezone.utc).isoformat(),
        "temporada": TEMPORADA,
        "total_jogos": total_jogos,
        "clubes": jogos_por_time,
    }

    with open("jogos.json", "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=2)

    print(f"Sucesso! {total_jogos} jogos salvos em jogos.json.")

if __name__ == "__main__":
    processar()
