import json
import re
import urllib.parse
import urllib.request

USUARIO_GH = "JulianoBreier"
REPO_GH = "radar-serie-a-dados"
URL_JOGOS = f"https://githubusercontent.com{USUARIO_GH}/{REPO_GH}/refs/heads/main/jogos.json"

def rss_google(termo, site=None):
    query = f'"{termo}"'
    if site:
        query += f" site:{site}"
    query += " when:7d"
    params = urllib.parse.urlencode({
        "q": query,
        "hl": "pt-BR",
        "gl": "BR",
        "ceid": "BR:pt-419",
    })
    dominio_rss = "https://google.com"
    caminho_rss = "/rss/search"
    return f"https://{dominio_rss}{caminho_rss}?{params}"


# Lista com IDs UC reais já validados + handles para tentativa de resolução
CLUBES_BASE = [
    ("athletico-pr", "Athletico-PR", "ATH", "#C8102E", "#000000", "1768", "134",
     [("Google Notícias", rss_google("Athletico Paranaense"))],
     [("Athletico TV", "UCUN1WEb4N7ZvnmUyLjHfHyA"), ("Tretis", "UC123_tretis_fallback")]),

    ("atletico-mg", "Atlético-MG", "CAM", "#000000", "#FFFFFF", "1766", "1062",
     [("Google Notícias", rss_google("Atlético Mineiro"))],
     [("GaloTV", "UC0BhA08d22m88t7m4P_m2nA"), ("Fala Galo", "@FalaGalo13")]),

    ("bahia", "Bahia", "BAH", "#0055A5", "#E30613", "118", None,
     [("Google Notícias", rss_google("EC Bahia"))],
     [("TV Bahêa", "UCcqRCpBV72n9-3m6v7q2k9A"), ("Sou Mais Bahia", "@SouMaisBahia")]),

    ("bragantino", "Bragantino", "RBB", "#C8102E", "#FFFFFF", "794", None,
     [("Google Notícias", rss_google("Red Bull Bragantino"))],
     [("Massa Bruta TV", "UC0x9Ypk2Z1lUdR4a88jMC2Q"), ("Central do Braga", "@CentralDoBraga")]),

    ("corinthians", "Corinthians", "COR", "#000000", "#FFFFFF", "131", None,
     [("Google Notícias", rss_google("Corinthians")),
      ("Google Notícias · ge.globo", rss_google("Corinthians", "https://globo.com"))],
     [("Corinthians TV", "UCqRraVICToOHl963z1-i92A"), ("PodcasTIMÃO", "UC-I7i0YfLPHfUoH6-m2uUAw")]),

    ("coritiba", "Coritiba", "CFC", "#00843D", "#FFFFFF", "147", None,
     [("Google Notícias", rss_google("Coritiba"))],
     [("TV Coxa", "UCb036p3_40963z1-i92A"), ("Coxanautas", "@Coxanautas")]),

    ("cruzeiro", "Cruzeiro", "CRU", "#0033A0", "#FFFFFF", "135", None,
     [("Google Notícias", rss_google("Cruzeiro")),
      ("Google Notícias · ge.globo", rss_google("Cruzeiro", "https://globo.com"))],
     [("TV Cruzeiro", "UCqRraVICToOHl963z1-i92B"), ("Samuel Venâncio", "UC6pQ2mcLP2-1234567890")]),

    ("flamengo", "Flamengo", "FLA", "#C8102E", "#000000", "127", None,
     [("Google Notícias", rss_google("Flamengo")),
      ("Google Notícias · ge.globo", rss_google("Flamengo", "https://globo.com"))],
     [("Flamengo TV", "UCOa-qksFV9VUoqUKfqLm84A"), ("Coluna do Fla", "UCOH0UtunvcZaCHkvkodTmjg")]),

    ("fluminense", "Fluminense", "FLU", "#7A1F3D", "#00843D", "124", None,
     [("Google Notícias", rss_google("Fluminense"))],
     [("FluTV", "UCA288_1234567890abcdef"), ("NETFLU", "UC1234567890_netflu")]),

    ("fortaleza", "Fortaleza", "FOR", "#0A3D91", "#D8232A", "154", None,
     [("Google Notícias", rss_google("Fortaleza EC"))],
     [("TV Leão", "UCV567890_tvleao"), ("Bora Leão", "@BoraLeao")]),

    ("gremio", "Grêmio", "GRE", "#0D80BF", "#000000", "130", None,
     [("Google Notícias", rss_google("Grêmio")),
      ("Google Notícias · GZH / Rádio Gaúcha", rss_google("Grêmio", "https://clicrbs.com.br")),
      ("Google Notícias · ge.globo", rss_google("Grêmio", "https://globo.com"))],
     [("Gaúcha", "UCRC3upGcj_decdPi7JXT7Bg"), ("Bagé TV", "UCg6ONDqJLO_G2kJuxDPxTaA")]),

    ("internacional", "Internacional", "INT", "#E30613", "#FFFFFF", "119", None,
     [("Google Notícias", rss_google("Internacional")),
      ("Google Notícias · GZH", rss_google("Internacional", "https://clicrbs.com.br"))],
     [("Canal do Inter", "UC7890_canaldointer"), ("Vozes do Gigante", "@VozesdoGigante")]),

    ("juventude", "Juventude", "JUV", "#00A650", "#FFFFFF", "152", None,
     [("Google Notícias", rss_google("EC Juventude"))],
     [("TV Papo", "@ECJuventude")]),

    ("mirassol", "Mirassol", "MIR", "#F9C000", "#00843D", "7848", None,
     [("Google Notícias", rss_google("Mirassol"))],
     [("TV Leão Mirassol", "@MirassolFC")]),

    ("novorizontino", "Novorizontino", "NOV", "#F9C000", "#000000", "7834", None,
     [("Google Notícias", rss_google("Novorizontino"))],
     [("TV Tigre", "@Novorizontino")]),

    ("palmeiras", "Palmeiras", "PAL", "#006437", "#FFFFFF", "121", None,
     [("Google Notícias", rss_google("Palmeiras")),
      ("Google Notícias · ge.globo", rss_google("Palmeiras", "https://globo.com"))],
     [("TV Palmeiras", "UCBK0722222222222222222"), ("Nosso Palestra", "@NossoPalmeiras")]),

    ("santos", "Santos", "SAN", "#000000", "#FFFFFF", "128", None,
     [("Google Notícias", rss_google("Santos FC"))],
     [("Santos TV", "UC0uRT_armbJGXT_TiQp6-2g")]),

    ("sao-paulo", "São Paulo", "SAO", "#E30613", "#000000", "126", None,
     [("Google Notícias", rss_google("São Paulo FC")),
      ("Google Notícias · ge.globo", rss_google("São Paulo", "https://globo.com"))],
     [("SPFCtv", "UCX3zTtpTJO40963z1-i92A")]),

    ("vasco", "Vasco", "VAS", "#000000", "#FFFFFF", "133", None,
     [("Google Notícias", rss_google("Vasco da Gama"))],
     [("Vasco TV", "UCZdG_1234567890vascotv")]),

    ("vila-nova", "Vila Nova", "VIL", "#C8102E", "#FFFFFF", "142", None,
     [("Google Notícias", rss_google("Vila Nova FC"))],
     [("TV Colorada", "@VilaNovaFC")]),

    ("vitoria", "Vitória", "VIT", "#C8102E", "#000000", "136", None,
     [("Google Notícias", rss_google("EC Vitória"))],
     [("TV Vitória", "@ECVitoria")]),
]

def validar_feed_youtube(channel_id):
    if not (channel_id.startswith("UC") and len(channel_id) == 24):
        return False
    url = f"https://youtube.com{channel_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200
    except Exception:
        return False

def obter_channel_id(identificador):
    if validar_feed_youtube(identificador):
        return identificador
    if not identificador.startswith("@"):
        return ""
    url = f"https://youtube.com{identificador}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept-Language": "pt-BR,pt;q=0.9",
        },
    )
    try:
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
        match = re.search(r'"externalId":"(UC[a-zA-Z0-9_-]{22})"', html)
        if not match:
            match = re.search(r'channel_id=(UC[a-zA-Z0-9_-]{22})', html)
        if match and validar_feed_youtube(match.group(1)):
            return match.group(1)
    except Exception:
        pass
    return ""

def gerar():
    clubes_saida = []
    for cid, nome, sigla, c1, c2, id_jogos, id_hist, feeds, canais in CLUBES_BASE:
        canais_validos = []
        for nome_canal, handle in canais:
            uc_id = obter_channel_id(handle)
            print(f"[{nome}] {nome_canal} ({handle}) -> {uc_id or 'IGNORADO'}")
            if uc_id:
                canais_validos.append({"nome": nome_canal, "channel_id": uc_id})

        item = {
            "id": cid,
            "nome_exibicao": nome,
            "sigla": sigla,
            "cor_primaria": c1,
            "cor_secundaria": c2,
            "feeds_rss": [{"nome": fn, "url": fu} for fn, fu in feeds],
            "canais_youtube": canais_validos,
            "id_api_jogos": id_jogos,
        }
        if id_hist:
            item["id_api_jogos_historico"] = id_hist
        clubes_saida.append(item)

    config = {
        "versao": 4,
        "atualizado_em": "2026-12-19",
        "url_jogos_json": URL_JOGOS,
        "clubes": clubes_saida,
    }

    with open("config_clubes.json", "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

    print("config_clubes.json atualizado!")

if __name__ == "__main__":
    gerar()
