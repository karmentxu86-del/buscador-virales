# Buscador de virales: lee posts publicos recientes de X (solo lectura)
# y crea un aviso (Issue) en GitHub con los mas vistos del dia.
import os, json, datetime, urllib.request, urllib.parse, urllib.error

X_TOKEN = os.environ["X_BEARER_TOKEN"]
GH_TOKEN = os.environ["GITHUB_TOKEN"]
REPO = os.environ["REPO"]

IDIOMAS = {"ja": "🇯🇵 Japonés", "en": "🇺🇸 Inglés", "es": "🇪🇸 Español"}
POR_IDIOMA = 40   # posts leidos por idioma y dia (cada post leido cuesta 0,005 $)
TOP = 15          # cuantos virales salen en el aviso


def pedir(url, headers, data=None, method="GET"):
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Error {e.code} en {url.split('?')[0]}: {e.read().decode()[:500]}")


def buscar(lang):
    desde = (datetime.datetime.now(datetime.timezone.utc)
             - datetime.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    params = {
        "query": f"lang:{lang} -is:retweet -is:reply -is:quote -has:links",
        "max_results": str(POR_IDIOMA),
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
            "idioma": IDIOMAS[lang],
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


todos = []
for lang in IDIOMAS:
    todos += buscar(lang)
todos.sort(key=lambda p: p["vistas"], reverse=True)

hoy = datetime.date.today().strftime("%d/%m/%Y")
partes = [f"Los {TOP} posts más vistos de las últimas 24 horas. Copia los que te gusten y pásaselos a Claude para modelarlos.\n"]
for i, p in enumerate(todos[:TOP], 1):
    partes.append(
        f"### {i}. {p['idioma']} · {bonito(p['vistas'])} vistas · "
        f"{bonito(p['likes'])} likes · {bonito(p['guardados'])} guardados\n"
        f"{p['enlace']}\n\n```\n{p['texto']}\n```\n"
    )

cuerpo = json.dumps({"title": f"Virales {hoy}", "body": "\n".join(partes)}).encode()
pedir(f"https://api.github.com/repos/{REPO}/issues",
      {"Authorization": f"Bearer {GH_TOKEN}",
       "Accept": "application/vnd.github+json",
       "Content-Type": "application/json"},
      data=cuerpo, method="POST")
print(f"Aviso creado con {min(TOP, len(todos))} virales.")
