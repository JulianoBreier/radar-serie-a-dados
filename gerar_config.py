import json
import re
import urllib.request

URL_JOGOS = "https://githubusercontent.com"

CLUBES_BASE = [
    ("athletico-pr", "Athletico-PR", "ATH", "#C8102E", "#000000", "1768", "134",
     [("Google Notícias", "https://google.com")],
     [("Athletico TV", "@AthleticoParanaense"), ("Tretis", "@CanalTretis")]),

    ("atletico-mg", "Atlético-MG", "CAM", "#000000", "#FFFFFF", "1766", "1062",
     [("Google Notícias", "https://google.com")],
     [("GaloTV", "@atletico"), ("Fala Galo", "@FalaGalo13")]),

    ("bahia", "Bahia", "BAH", "#0055A5", "#E30613", "118", None,
     [("Google Notícias", "https://google.com")],
     [("TV Bahêa", "@TvBahea"), ("Sou Mais Bahia", "@SouMaisBahia")]),

    ("bragantino", "Bragantino", "RBB", "#C8102E", "#FFFFFF", "794", None,
     [("Google Notícias", "https://google.com")],
     [("Massa Bruta TV", "UC0x9Ypk2Z1lUdR4a88jMC2Q"), ("Central do Braga", "@CentralDoBraga")]),

    ("corinthians", "Corinthians", "COR", "#000000", "#FFFFFF", "131", None,
     [("Google Notícias", "https://google.com")],
     [("Corinthians TV", "@corinthians"), ("PodcasTIMÃO", "UC-I7i0YfLPHfUoH6-m2uUAw"), ("Meu Timão", "@MeuTimao")]),

    ("coritiba", "Coritiba", "CFC", "#00843D", "#FFFFFF", "147", None,
     [("Google Notícias", "https://google.com")],
     [("TV Coxa", "@TVCoxa"), ("Coxanautas", "@Coxanautas")]),

    ("cruzeiro", "Cruzeiro", "CRU", "#0033A0", "#FFFFFF", "135", None,
     [("Google Notícias", "https://google.com")],
     [("TV Cruzeiro", "@cruzeiro"), ("Samuel Venâncio", "@SamuelVenancio")]),

    ("flamengo", "Flamengo", "FLA", "#C8102E", "#000000", "127", None,
     [("Google Notícias", "https://google.com"),
      ("Google Notícias · ge.globo", "https://google.com")],
     [("Flamengo TV", "@flamengo"), ("Coluna do Fla", "@ColunadoFla"), ("Flazoeiro", "@Flazoeiro")]),

    ("fluminense", "Fluminense", "FLU", "#7A1F3D", "#00843D", "124", None,
     [("Google Notícias", "https://google.com")],
     [("FluTV", "@fluminensefc"), ("NETFLU", "@NETFLU")]),

    ("fortaleza", "Fortaleza", "FOR", "#0A3D91", "#D8232A", "154", None,
     [("Google Notícias", "https://google.com")],
     [("TV Leão", "@fortalezaec"), ("Bora Leão", "@BoraLeao")]),

    ("gremio", "Grêmio", "GRE", "#0D80BF", "#000000", "130", None,
     [("Google Notícias", "https://google.com"),
      ("Google Notícias · GZH / Rádio Gaúcha", "https://google.com"),
      ("Google Notícias · ge.globo", "https://google.com")],
     [("Gaúcha", "UCRC3upGcj_decdPi7JXT7Bg"), ("Bagé TV", "UCg6ONDqJLO_G2kJuxDPxTaA")]),

    ("internacional", "Internacional", "INT", "#E30613", "#FFFFFF", "119", None,
     [("Google Notícias", "https://google.com")],
     [("Canal do Inter", "@scinternacional"), ("Vozes do Gigante", "@VozesdoGigante")]),

    ("juventude", "Juventude", "JUV", "#00A650", "#FFFFFF", "152", None,
     [("Google Notícias", "https://google.com")],
     [("TV Papo", "@ECJuventude"), ("Rádio Caxias", "@RadioCaxias")]),

    ("mirassol", "Mirassol", "MIR", "#F9C000", "#00843D", "7848", None,
     [("Google Notícias", "https://google.com")],
     [("TV Leão Mirassol", "@MirassolFC"), ("Diário da Região", "@DiarioDaRegiao")]),

    ("novorizontino", "Novorizontino", "NOV", "#F9C000", "#000000", "7834", None,
     [("Google Notícias", "https://google.com")],
     [("TV Tigre", "@Novorizontino"), ("Futebol Interior", "@FutebolInterior")]),

    ("palmeiras", "Palmeiras", "PAL", "#006437", "#FFFFFF", "121", None,
     [("Google Notícias", "https://google.com"),
      ("Google Notícias · ge.globo", "https://google.com")],
     [("TV Palmeiras", "@Palmeiras"), ("Nosso Palestra", "@NossoPalmeiras"), ("Verdazzo", "@Verdazzo")]),

    ("santos", "Santos", "SAN", "#000000", "#FFFFFF", "128", None,
     [("Google Notícias", "https://google.com")],
     [("Santos TV", "@santosfc"), ("De Olho no Peixe", "@DeOlhoNoPeixe")]),

    ("sao-paulo", "São Paulo", "SAO", "#E30613", "#000000", "126", None,
     [("Google Notícias", "https://google.com")],
     [("SPFCtv", "@saopaulofc"), ("Arnaldo e Tironi", "@ArnaldoeTironi")]),

    ("vasco", "Vasco", "VAS", "#000000", "#FFFFFF", "133", None,
     [("Google Notícias", "https://google.com")],
     [("Vasco TV", "@vascodagama2108"), ("Atenção Vascaínos", "@AtencaoVascainos")]),

    ("vila-nova", "Vila Nova", "VIL", "#C8102E", "#FFFFFF", "142", None,
     [("Google Notícias", "https://google.com")],
     [("TV Colorada", "@VilaNovaFC"), ("Feras do Esporte", "@FerasDoEsporte")]),

    ("vitoria", "Vitória", "VIT", "#C8102E", "#000000", "136", None,
     [("Google Notícias", "https://google.com")],
     [("TV Vitória", "@ECVitoria"), ("Canto Rubro-Negro", "@CantoRubroNegro")]),
]

def obter_channel_id(identificador):
    if identificador.startswith("UC") and len(identificador) == 24:
        return identificador
    dominio = "https://youtube.com"
    url = f"https://{dominio}/{identificador}"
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
        return match.group(1) if match else ""
    except Exception as e:
        print(f"Aviso ao resolver {identificador}: {e}")
        return ""

def gerar():
    clubes_saida = []
    for cid, nome, sigla, c1, c2, id_jogos, id_hist, feeds, canais in CLUBES_BASE:
        canais_validos = []
        for nome_canal, handle in canais:
            uc_id = obter_channel_id(handle)
            print(f"[{nome}] {nome_canal} ({handle}) -> {uc_id or 'NÃO ENCONTRADO'}")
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
        "versao": 3,
        "atualizado_em": "2026-12-19",
        "url_jogos_json": URL_JOGOS,
        "clubes": clubes_saida,
    }

    with open("config_clubes.json", "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

    print("Arquivo config_clubes.json gerado com sucesso!")

if __name__ == "__main__":
    gerar()
