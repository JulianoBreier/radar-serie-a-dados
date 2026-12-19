import json
import re
import urllib.request

CANAIS_POR_CLUBE = {
    "athletico-pr": [("Athletico TV", "@AthleticoParanaense"), ("Tretis", "@CanalTretis")],
    "atletico-mg": [("GaloTV", "@atletico"), ("Fala Galo", "@FalaGalo13")],
    "bahia": [("TV Bahêa", "@TvBahea"), ("Sou Mais Bahia", "@SouMaisBahia")],
    "bragantino": [("Massa Bruta TV", "UC0x9Ypk2Z1lUdR4a88jMC2Q"), ("Central do Braga", "@CentralDoBraga")],
    "corinthians": [("Corinthians TV", "@corinthians"), ("PodcasTIMÃO", "UC-I7i0YfLPHfUoH6-m2uUAw")],
    "coritiba": [("TV Coxa", "@TVCoxa"), ("Coxanautas", "@Coxanautas")],
    "cruzeiro": [("TV Cruzeiro", "@cruzeiro"), ("Samuel Venâncio", "@SamuelVenancio")],
    "flamengo": [("Flamengo TV", "@flamengo"), ("Coluna do Fla", "@ColunadoFla")],
    "fluminense": [("FluTV", "@fluminensefc"), ("NETFLU", "@NETFLU")],
    "fortaleza": [("TV Leão", "@fortalezaec"), ("Bora Leão", "@BoraLeao")],
    "gremio": [("Gaúcha", "UCRC3upGcj_decdPi7JXT7Bg"), ("Bagé TV", "UCg6ONDqJLO_G2kJuxDPxTaA")],
    "internacional": [("Canal do Inter", "@scinternacional"), ("Vozes do Gigante", "@VozesdoGigante")],
    "juventude": [("TV Papo", "@ECJuventude"), ("Rádio Caxias", "@RadioCaxias")],
    "mirassol": [("TV Leão Mirassol", "@MirassolFC"), ("Diário da Região", "@DiarioDaRegiao")],
    "novorizontino": [("TV Tigre", "@Novorizontino"), ("Futebol Interior", "@FutebolInterior")],
    "palmeiras": [("TV Palmeiras", "@Palmeiras"), ("Nosso Palestra", "@NossoPalmeiras")],
    "santos": [("Santos TV", "@santosfc"), ("De Olho no Peixe", "@DeOlhoNoPeixe")],
    "sao-paulo": [("SPFCtv", "@saopaulofc"), ("Arnaldo e Tironi", "@ArnaldoeTironi")],
    "vasco": [("Vasco TV", "@vascodagama2108"), ("Atenção Vascaínos", "@AtencaoVascainos")],
    "vila-nova": [("TV Colorada", "@VilaNovaFC"), ("Feras do Esporte", "@FerasDoEsporte")],
    "vitoria": [("TV Vitória", "@ECVitoria"), ("Canto Rubro-Negro", "@CantoRubroNegro")],
}

def obter_channel_id(identificador):
    if identificador.startswith("UC") and len(identificador) == 24:
        return identificador
    url = f"https://www.youtube.com/{identificador}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
        match = re.search(r'"externalId":"(UC[a-zA-Z0-9_-]{22})"', html)
        if not match:
            match = re.search(r'channel_id=(UC[a-zA-Z0-9_-]{22})', html)
        return match.group(1) if match else ""
    except Exception as e:
        print(f"Erro em {identificador}: {e}")
        return ""

if __name__ == "__main__":
    resultado = {}
    for clube, lista in CANAIS_POR_CLUBE.items():
        resultado[clube] = []
        for nome, handle in lista:
            cid = obter_channel_id(handle)
            print(f"{clube} | {nome}: {cid}")
            if cid:
                resultado[clube].append({"nome": nome, "channel_id": cid})
    with open("canais_resolvidos.json", "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)
