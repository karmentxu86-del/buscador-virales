#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Radar de virales + auditoria de cuentas, sobre la API de X.
- Modo RADAR (por defecto): busca virales recientes, calcula VISTAS/HORA,
  los ordena por ese ritmo y marca un SEMAFORO de saturacion por formato.
- Modo AUDITAR: si defines la variable AUDIT_USER (un @ sin arroba),
  analiza esa cuenta publica: media de visualizaciones, mejores horas
  y sus mejores posts. No necesita la contrasena de nadie: solo datos publicos.

La app SOLO LEE. Nunca publica, ni da me gusta, ni sigue a nadie.
"""

import os
import sys
import json
import datetime
import urllib.request
import urllib.parse

# ----- Token (tolera "Bearer ", varios tokens o espacios en el secreto) -----
X_TOKEN = max(
    os.environ["X_BEARER_TOKEN"].replace("Bearer ", "").split(),
    key=lambda t: (t.startswith("AAAA"), len(t)),
)

REPO = os.environ.get("REPO", "")
GH_TOKEN = os.environ.get("GITHUB_TOKEN", "")
AUDIT_USER = os.environ.get("AUDIT_USER", "").lstrip("@").strip()

FILTRO = "-is:retweet -is:reply -is:quote -has:links"

# Solo mostramos en el radar posts que ya tengan al menos estas visitas
# (para que no salgan publicaciones diminutas de 3 visitas).
MIN_VISTAS = 5000

# Palabras clave para detectar formatos repetidos (semaforo de saturacion)
FORMATOS = {
    "mitos vs realidad": ["mito", "realidad", "myth", "reality"],
    "ranking paises": ["pais", "paises", "country", "countries", "ranking"],
    "suegra/cuñada": ["suegra", "cuñada", "mother-in-law", "sister-in-law"],
    "grupo whatsapp": ["whatsapp", "grupo", "group chat", "line"],
    "dinero/factura": ["euro", "yen", "$", "factura", "bizum", "fee", "refund"],
}

BUSQUEDAS = [
    ("🇯🇵 Japonés", f"(私 OR 夫 OR 妻 OR 母 OR 友達 OR 上司) lang:ja {FILTRO}", "historias"),
    ("🇺🇸 Inglés", f"(my OR me OR husband OR boss OR neighbor) lang:en {FILTRO}", "historias"),
    ("🇪🇸 Español", f"(mi OR me OR marido OR suegra OR jefe) lang:es {FILTRO}", "historias"),
    ("🧳 SaNeLi (viajes)", f"(país OR viajar OR ranking OR extranjero OR países) lang:es {FILTRO}", "viajes"),
]

API = "https://api.x.com/2/tweets/search/recent"


def pedir(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {X_TOKEN}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def horas_desde(created_at):
    t = datetime.datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    ahora = datetime.datetime.now(datetime.timezone.utc)
    h = (ahora - t).total_seconds() / 3600.0
    return max(h, 0.25)  # minimo 15 min para no inflar


def vistas_por_hora(tw):
    m = tw.get("public_metrics", {})
    imp = m.get("impression_count", 0)
    return imp / horas_desde(tw["created_at"]), imp


def buscar_virales():
    bloques = []
    conteo_formato = {k: 0 for k in FORMATOS}

    for nombre, query, _ in BUSQUEDAS:
        params = urllib.parse.urlencode({
            "query": query,
            "max_results": 100,
            "sort_order": "relevancy",   # trae los más relevantes, no solo los más nuevos
            "tweet.fields": "created_at,public_metrics,lang",
        })
        try:
            data = pedir(f"{API}?{params}")
        except Exception as e:
            bloques.append(f"### {nombre}\n⚠️ Error: {e}\n")
            continue

        tweets = data.get("data", [])
        # ritmo de vistas/hora
        for tw in tweets:
            vph, imp = vistas_por_hora(tw)
            tw["_vph"] = vph
            tw["_imp"] = imp
            texto = tw.get("text", "").lower()
            for fmt, claves in FORMATOS.items():
                if any(c.lower() in texto for c in claves):
                    conteo_formato[fmt] += 1

        # nos quedamos solo con los que ya tienen tirón, y ordenamos por vistas/hora
        grandes = [t for t in tweets if t["_imp"] >= MIN_VISTAS]
        grandes.sort(key=lambda t: t["_vph"], reverse=True)
        top = grandes[:8]

        lineas = [f"### {nombre}"]
        for tw in top:
            vph = int(tw["_vph"])
            imp = tw["_imp"]
            frag = " ".join(tw.get("text", "").split())[:90]
            url = f"https://x.com/i/status/{tw['id']}"
            lineas.append(f"- 🚀 **{vph:,}/h** · {imp:,} vistas · [ver]({url})\n  > {frag}…")
        if len(lineas) == 1:
            lineas.append(f"_(ahora mismo no hay nada por encima de {MIN_VISTAS:,} vistas)_")
        bloques.append("\n".join(lineas))

    # semaforo
    sem = ["### 🚦 Semáforo de saturación (apariciones hoy)"]
    for fmt, n in sorted(conteo_formato.items(), key=lambda x: -x[1]):
        luz = "🟢" if n <= 4 else ("🟠" if n <= 10 else "🔴")
        sem.append(f"- {luz} {fmt}: {n}")
    bloques.append("\n".join(sem))

    return "\n\n".join(bloques)


def auditar(usuario):
    # id del usuario (dato publico)
    u = pedir(f"https://api.x.com/2/users/by/username/{usuario}")
    uid = u["data"]["id"]
    params = urllib.parse.urlencode({
        "max_results": 100,
        "tweet.fields": "created_at,public_metrics",
        "exclude": "retweets,replies",
    })
    data = pedir(f"https://api.x.com/2/users/{uid}/tweets?{params}")
    tweets = data.get("data", [])
    if not tweets:
        return f"No he podido leer posts de @{usuario}."

    imps = [t.get("public_metrics", {}).get("impression_count", 0) for t in tweets]
    media = sum(imps) / len(imps)

    # mejores horas (por media de vistas)
    por_hora = {}
    for t in tweets:
        h = datetime.datetime.fromisoformat(t["created_at"].replace("Z", "+00:00"))
        # pasar a hora de España (UTC+1 aprox)
        hora = (h.hour + 1) % 24
        por_hora.setdefault(hora, []).append(
            t.get("public_metrics", {}).get("impression_count", 0))
    rank_horas = sorted(por_hora.items(),
                        key=lambda x: sum(x[1]) / len(x[1]), reverse=True)[:3]

    # mejores posts
    tops = sorted(tweets,
                  key=lambda t: t.get("public_metrics", {}).get("impression_count", 0),
                  reverse=True)[:5]

    out = [f"## 🩺 Auditoría de @{usuario}",
           f"- Posts analizados: {len(tweets)}",
           f"- Media de visualizaciones: **{int(media):,}**",
           "",
           "**Mejores horas para publicar (hora España):**"]
    for hora, lista in rank_horas:
        out.append(f"- {hora:02d}:00 → media {int(sum(lista)/len(lista)):,}")
    out.append("")
    out.append("**Sus mejores posts:**")
    for t in tops:
        imp = t.get("public_metrics", {}).get("impression_count", 0)
        frag = " ".join(t.get("text", "").split())[:80]
        url = f"https://x.com/i/status/{t['id']}"
        out.append(f"- {imp:,} vistas · [ver]({url})\n  > {frag}…")
    return "\n".join(out)


def publicar_issue(titulo, cuerpo):
    if not (REPO and GH_TOKEN):
        print(cuerpo)
        return
    url = f"https://api.github.com/repos/{REPO}/issues"
    payload = json.dumps({"title": titulo, "body": cuerpo}).encode()
    req = urllib.request.Request(url, data=payload, method="POST", headers={
        "Authorization": f"Bearer {GH_TOKEN}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        print("Issue creada:", r.status)


def main():
    hoy = datetime.date.today().strftime("%d/%m/%Y")
    if AUDIT_USER:
        cuerpo = auditar(AUDIT_USER)
        publicar_issue(f"Auditoría @{AUDIT_USER} {hoy}", cuerpo)
    else:
        cuerpo = buscar_virales()
        publicar_issue(f"Virales {hoy}", cuerpo)


if __name__ == "__main__":
    main()
