# Buscador de virales: lee posts publicos recientes de X (solo lectura)
# y crea un aviso (Issue) en GitHub con los mas vistos del dia.
import os, json, datetime, urllib.request, urllib.parse, urllib.error

X_TOKEN = max(os.environ["X_BEARER_TOKEN"].replace("Bearer ", "").split(), key=lambda t: (t.startswith("AAAA"), len(t)))
GH_TOKEN = os.environ["GITHUB_TOKEN"]
REPO = os.environ["REPO"]

POR_BUSQUEDA = 30   # posts leidos por busqueda y dia (cada post leido cuesta 0,005 $)
FILTRO = "-is:retweet -is:reply -is:quote -has:links"

# (nombre, consulta, grupo)
BUSQUEDAS = [
    ("🇯🇵 Japonés", f"(私 OR 夫 OR 妻 OR 母 OR 友達 OR 上司) lang:ja {FILTRO}", "historias"),
    ("🇺🇸 Inglés", f"(my OR me OR husband OR boss OR neighbor) lang:en {FILTRO}", "historias"),
    ("🇪🇸 Español", f"(mi OR me OR marido OR suegra OR jefe) lang:es {FILTRO}", "historias"),
    ("🇺🇸 Inglés", f"lang:en {FILTRO}", "historias"),
    ("🇪🇸 Español", f"lang:es {FILTRO}", "historias"),
    ("🌍 Viajes y países", "lang:es (países OR paises OR ciudades OR viajar OR viaje "
     "OR turistas OR ranking OR \"top 10\" OR \"del mundo\") " + FILTRO, "saneli"),
]
CUANTOS = {"historias": 10, "saneli": 5}


def pedir(url, headers, data=None, method="GET"):
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Error {e.code} en {url.split('?')[0]}: {e.read().decode()[:500]}")


def buscar(nombre, consulta):
    desde = (datetime.datetime.now(datetime.timezone.utc)
             - datetime.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    params = {
        "query": consulta,
        "max_results": str(POR_BUSQUEDA),
        "sort_order": "relevancy",
        "start_time": desde,
        "tweet.fields": "public_metrics,created_at,note_tweet",
    }
    url = "https://api.x.com/2/tweets/search/recent?" + urllib.parse.urlencode(params)
    datos = pedir(url, {"Authorization": f"Bearer {X_TOKEN}"})
    posts = []
    for t in datos.get("data", []):
        m = t.get("public_metrics", {})
        texto = (t.get("note_tweet") or {}).get("text") or t.get("text", "")
        posts.append({
            "id": t["id"],
            "origen": nombre,
            "vistas": m.get("impression_count", 0),
            "likes": m.get("like_count", 0),
            "guardados": m.get("bookmark_count", 0),
            "enlace": f"https://x.com/i/web/status/{t['id']}",
            "texto": texto[:3000],
        })
    return posts


def bonito(n):
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M".replace(".", ",")
    if n >= 1_000:
        return f"{n/1_000:.1f}K".replace(".", ",")
    return str(n)


grupos = {"historias": [], "saneli": []}
vistos = set()
for nombre, consulta, grupo in BUSQUEDAS:
    for p in buscar(nombre, consulta):
        if p["id"] not in vistos:
            vistos.add(p["id"])
            grupos[grupo].append(p)

titulos = {
    "historias": "📖 HISTORIAS (para Nyxa, Lexie y Sandrix)",
    "saneli": "🌍 VIAJES Y PAÍSES (para SaNeLi)",
}
partes = ["Los posts más vistos de las últimas 24 horas. Copia los que te gusten y pásaselos a Claude diciendo para qué cuenta.\n"]
for grupo, lista in grupos.items():
    lista.sort(key=lambda p: p["vistas"], reverse=True)
    partes.append(f"## {titulos[grupo]}\n")
    for i, p in enumerate(lista[:CUANTOS[grupo]], 1):
        partes.append(
            f"### {i}. {p['origen']} · {bonito(p['vistas'])} vistas · "
            f"{bonito(p['likes'])} likes · {bonito(p['guardados'])} guardados\n"
            f"{p['enlace']}\n\n```\n{p['texto']}\n```\n"
        )

hoy = datetime.date.today().strftime("%d/%m/%Y")
cuerpo = json.dumps({"title": f"Virales {hoy}", "body": "\n".join(partes)}).encode()
pedir(f"https://api.github.com/repos/{REPO}/issues",
      {"Authorization": f"Bearer {GH_TOKEN}",
       "Accept": "application/vnd.github+json",
       "Content-Type": "application/json"},
      data=cuerpo, method="POST")
print("Aviso creado.")
