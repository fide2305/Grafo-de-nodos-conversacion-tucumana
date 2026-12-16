import numpy as np
import networkx as nx
import pandas as pd
import duckdb as db
import matplotlib.pyplot as plt


# %% carga
datos = pd.read_csv("data.csv")
 
# Limpieza: numeración tipo Spyder (0 = índice, 1 = CONTENT, ...).
# Quedan 0 , 2, 3, 4 y de la 12 al final.
# %% limpieza

datosLimpios = db.sql("""
    SELECT
        autor_handle            AS autor,
        "MENTION TYPE"          AS sentimiento,
        "X"                     AS tipo_post,
        tipo_interaccion,
        direccion,
        direccion_principal,
        negritas,
        negritas_cuentas,
        texto_cortado,
        url
    FROM datos
""").df()

# %% sectores y colores
sector = {
    # Jaldistas
    "osvaldojaldo": "Jaldistas",
    "acevedomiguelok": "Jaldistas",
    "rossanachahla": "Jaldistas",
    "dariomonterosok": "Jaldistas",
    "fedemassotuc": "Jaldistas",
    "javier_noguera": "Jaldistas",
    "amado_regino": "Jaldistas",
    "gladysmedinaok": "Jaldistas",
    "carovargastuc": "Jaldistas",
    "gildapedicone": "Jaldistas",
    "leg_montaldo": "Jaldistas",
    "contadorabad": "Jaldistas",
    "luismedinaruiz4": "Jaldistas",
    "ingmarcelonazur": "Jaldistas",
    "javiermorofok": "Jaldistas",
    "juanluisperezok": "Jaldistas",
    "jrascarate": "Jaldistas",
    "marioaleito": "Jaldistas",
    "gastoneggomez": "Jaldistas",
    "fredytoscano": "Jaldistas",
    "claudiovinaok": "Jaldistas",
    "legwberarducci": "Jaldistas",
    "rtigremoreno": "Jaldistas",
    "carlosnajarok": "Jaldistas",
    "gobiernotucuman": "Jaldistas",
    "leovildoza": "Jaldistas",
    # Manzuristas
    "juanmanzurok": "Manzuristas",
    "pyedlin": "Manzuristas",
    "cisneros_tuc": "Manzuristas",
    "gabiyedlin": "Manzuristas",
    # Libertarios
    "catalanlisandro": "Libertarios",
    "pellifederico": "Libertarios",
    "solemolinuevo": "Libertarios",
    "gerardohuesenok": "Libertarios",
    "llatucoficial": "Libertarios",
    "lla_diputados": "Libertarios",
    "manuguisone": "Libertarios",
    "drmolinuevo": "Libertarios",
    "omodeopaula": "Libertarios",
    "ssebastianmurga": "Libertarios",
    "fedyliber": "Libertarios",
    "creotucuman": "Libertarios",
    # Camperistas
    "mariano_campero": "Camperistas",
    "pmacchiarola": "Camperistas",
    "mauricioargiro": "Camperistas",
    "muniyerbabuena": "Camperistas",
    "manuelcourel": "Camperistas",
    "javierjantus": "Camperistas",
    "agustina_simonp": "Camperistas",
    "hernanganen": "Camperistas",
    "esperguinolmos": "Camperistas",
}

# %% cuentas clasificadas (no son actores políticos: van con el color de su espacio, sin contorno)
# Las que tenían '-' o quedaron vacías siguen como 'Otros' (neutras).
clasificadas = {
    # Peronismo (apoyo): militantes / bots / apoyadores del peronismo
    "tucumanismo": "Peronismo (apoyo)",
    "ejaldodeperon": "Peronismo (apoyo)",
    "changuitotuc": "Peronismo (apoyo)",
    "jaldo2027": "Peronismo (apoyo)",
    "digitaltuc": "Peronismo (apoyo)",
    "esecabello": "Peronismo (apoyo)",
    "tucumanalerta": "Peronismo (apoyo)",
    "pasatuc": "Peronismo (apoyo)",
    "compadetucuman": "Peronismo (apoyo)",
    "alexlonestar01": "Peronismo (apoyo)",
    "felipecarrzk": "Peronismo (apoyo)",
    "migagarcia65": "Peronismo (apoyo)",
    "florenciambxb": "Peronismo (apoyo)",
    "estebanrodt03p": "Peronismo (apoyo)",
    "solepazzz": "Peronismo (apoyo)",
    "lucastnovoa": "Peronismo (apoyo)",
    "rferrazzano": "Peronismo (apoyo)",
    "javiermndza": "Peronismo (apoyo)",
    "alexguijarro75": "Peronismo (apoyo)",
    "mateoperez85": "Peronismo (apoyo)",
    "flavioaripsosa": "Peronismo (apoyo)",
    "ezequielcorrea": "Peronismo (apoyo)",
    "sofiasosi5emc": "Peronismo (apoyo)",
    "pichonsegura": "Peronismo (apoyo)",
    "chela_tucumana": "Peronismo (apoyo)",
    "carlavlllb": "Peronismo (apoyo)",
    "paulinagompj": "Peronismo (apoyo)",
    "dknoperonista": "Peronismo (apoyo)",
    "morochatucuman": "Peronismo (apoyo)",
    "leanhierro": "Peronismo (apoyo)",
    "zulemacarrhl": "Peronismo (apoyo)",
    "peroneta_tucu": "Peronismo (apoyo)",
    "geno1957ok": "Peronismo (apoyo)",
    "tellaperalta": "Peronismo (apoyo)",
    "guadalupeee26": "Peronismo (apoyo)",
    "eltucudeperon_": "Peronismo (apoyo)",
    "canichesmanzur": "Peronismo (apoyo)",
    "gabygonzaveron": "Peronismo (apoyo)",
    "jardinperonista": "Peronismo (apoyo)",
    "kukaniera": "Peronismo (apoyo)",
    "_castalan": "Peronismo (apoyo)",
    "_beatriz_medina": "Peronismo (apoyo)",
    "tamberodtrancas": "Peronismo (apoyo)",
    "juarezleonor53": "Peronismo (apoyo)",
    "evitatucumana": "Peronismo (apoyo)",
    "muypolitizhada": "Peronismo (apoyo)",
    "jaldoricotero": "Peronismo (apoyo)",
    "Tucu_Peronista": "Peronismo (apoyo)",
    "fabriciomolinaf": "Peronismo (apoyo)",
    # LLA (apoyo): militantes / bots / apoyadores de LLA
    "rickgraciebjj": "LLA (apoyo)",
    "malevo97": "LLA (apoyo)",
    "ines_andina": "LLA (apoyo)",
    "lic_pichicho": "LLA (apoyo)",
    "molestotucumano": "LLA (apoyo)",
    "jemilianoromano": "LLA (apoyo)",
    "fedesmt": "LLA (apoyo)",
    "leodonelli": "LLA (apoyo)",
    "kildofris": "LLA (apoyo)",
    "maicolagustn1": "LLA (apoyo)",
    "federicoveiga_": "LLA (apoyo)",
    "elmerogero": "LLA (apoyo)",
    "pedromihovilce1": "LLA (apoyo)",
    "nicoaguero18": "LLA (apoyo)",
    "jmilei": "LLA (apoyo)",
    "elias23181222": "LLA (apoyo)",
    "eldelfernecito": "LLA (apoyo)",
    "inocenza7": "LLA (apoyo)",
    "jandrosolari": "LLA (apoyo)",
    "gero_acu7350": "LLA (apoyo)",
    "identifaz": "LLA (apoyo)",
    "juande25ychile": "LLA (apoyo)",
    "josecitors": "LLA (apoyo)",
    "olivera_okk": "LLA (apoyo)",
    "hergato": "LLA (apoyo)",
    "donpato87": "LLA (apoyo)",
    "lobistaliberal": "LLA (apoyo)",
    "juanblancojc": "LLA (apoyo)",
    "slaughterafk": "LLA (apoyo)",
    "aledkno94": "LLA (apoyo)",
    "ezeaguilera_": "LLA (apoyo)",
    "charly_albano": "LLA (apoyo)",
    "fedewillians": "LLA (apoyo)",
    "radiokaosr": "LLA (apoyo)",
    "rickyicordero": "LLA (apoyo)",
    "adry1bc": "LLA (apoyo)",
    "analialani6713": "LLA (apoyo)",
    "felipietas": "LLA (apoyo)",
    "alvaroapud": "LLA (apoyo)",
    "nuevoimperioarg": "LLA (apoyo)",
    "arielreyna1971": "LLA (apoyo)",
    "pablozmr": "LLA (apoyo)",
    "jorgevictorwest": "LLA (apoyo)",
    "normaS36736": "LLA (apoyo)",
    "drz073": "LLA (apoyo)",
    "lukasmartin81": "LLA (apoyo)",
    "tucxderecha" : "LLA (apoyo)",
    # Medios: medios de comunicación y periodistas
    "elsiglotucuman": "Medios",
    "desalienado": "Medios",
    "lagacetatucuman": "Medios",
    "alvaroaurane": "Medios",
    "radiotucuman971": "Medios",
    "roquegaleano": "Medios",
    "nortemultimedio": "Medios",
    "rearteramiro": "Medios",
    "marcealcortaok": "Medios",
    "elavisperook": "Medios",
    "contextocomar": "Medios"

}

colores = {
    "Jaldistas":   "#1f4fd1",   # azul
    "Manzuristas": "#6b8e23",   # verde oliva
    "Libertarios": "#7b2cbf",   # violeta
    "Camperistas": "#f2c200",   # amarillo
    # Mismo color que su espacio, pero sin contorno dorado
    "Peronismo (apoyo)": "#1f4fd1",   # azul (como Jaldistas)
    "LLA (apoyo)":       "#7b2cbf",   # violeta (como Libertarios)
    "Medios":            "#d00000",   # rojo fuerte
    "Otros":       "#c8c8c8",   # gris (el resto de la conversación)
}

# %% aristas
aristas = db.sql("""
    WITH m AS (
        SELECT lower(trim(autor)) AS origen,
               lower(trim(unnest(string_split(direccion, '|')))) AS destino
        FROM datosLimpios
        WHERE direccion IS NOT NULL AND direccion <> ''
    )
    SELECT origen, destino,
           count(*)      AS weight,
           1.0 / count(*) AS distancia
    FROM m
    WHERE origen <> destino
    GROUP BY origen, destino
    ORDER BY weight DESC, origen, destino   -- desempate fijo: el layout sale igual en cada corrida
""").df()

# %% grafo
G = nx.from_pandas_edgelist(
    aristas, source="origen", target="destino",
    edge_attr=["weight", "distancia"],
    create_using=nx.DiGraph,
)

for n in G.nodes:
    s = sector.get(n) or clasificadas.get(n, "Otros")
    G.nodes[n]["cargo"] = n in sector      # político / gobernador / con cargo -> contorno dorado
    G.nodes[n]["sector"] = s
    G.nodes[n]["color"] = colores[s]
    G.nodes[n]["recibidas"] = G.in_degree(n, weight="weight")   # menciones que recibe
    G.nodes[n]["hechas"] = G.out_degree(n, weight="weight")     # menciones que hace

# %% metricas
nx.set_node_attributes(G, nx.in_degree_centrality(G), "grado_in")
nx.set_node_attributes(G, nx.out_degree_centrality(G), "grado_out")
nx.set_node_attributes(G, nx.closeness_centrality(G, distance="distancia"), "cercania")
nx.set_node_attributes(G, nx.betweenness_centrality(G, weight="distancia"), "intermediacion")

# %% grafico
# Se grafica solo la componente más conectada
H = G.subgraph(max(nx.weakly_connected_components(G), key=len))
pos = nx.spring_layout(H.to_undirected(), weight="weight", k=6 / len(H) ** 0.5 * 5, iterations=500, seed=42)

tam = [4 + H.nodes[n]["recibidas"] ** 0.5 * 6 for n in H]
col = [H.nodes[n]["color"] for n in H]

fig, ax = plt.subplots(figsize=(22, 16))
nx.draw_networkx_edges(H, pos, ax=ax, alpha=0.15, arrows=False,
                       width=[0.3 + H[u][v]["weight"] * 0.2 for u, v in H.edges])
DORADO = "#d4a017"
idx = {n: i for i, n in enumerate(H)}
nl = [n for n in H if not H.nodes[n]["cargo"]]
cl = [n for n in H if H.nodes[n]["cargo"]]      # político / con cargo, se dibujan arriba
nx.draw_networkx_nodes(H, pos, ax=ax, nodelist=nl, node_size=[tam[idx[n]] for n in nl],
                       node_color=[H.nodes[n]["color"] for n in nl], linewidths=0.3, edgecolors="white")
# redondel dorado = un círculo dorado más grande detrás del nodo (así no tapa el color)
nx.draw_networkx_nodes(H, pos, ax=ax, nodelist=cl, node_size=[tam[idx[n]] * 1.6 + 25 for n in cl],
                       node_color=DORADO, linewidths=0)
nx.draw_networkx_nodes(H, pos, ax=ax, nodelist=cl, node_size=[tam[idx[n]] for n in cl],
                       node_color=[H.nodes[n]["color"] for n in cl], linewidths=0)
ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=c, label=s) for s, c in colores.items()]
          + [plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=DORADO,
                        markeredgewidth=2, label="Político / con cargo")])
ax.set_title("Conversación política Tucumán: menciones entre cuentas")
xs, ys = zip(*pos.values())
ax.set_xlim(np.percentile(xs, 1), np.percentile(xs, 99))   # zoom al núcleo, recorta outliers
ax.set_ylim(np.percentile(ys, 1), np.percentile(ys, 99))
ax.axis("off")
plt.tight_layout()
plt.savefig("grafo.png", dpi=200)
plt.show()

ads = pd.DataFrame.from_dict(dict(G.nodes(data=True)), orient="index").rename_axis("cuenta")

# %% CSV de cuentas más importantes
grado = pd.DataFrame({
    "cuenta": [n for n in G.nodes],
    "conexiones": [G.degree(n) for n in G.nodes],                     # cuentas distintas
    "menciones": [G.degree(n, weight="weight") for n in G.nodes],     # total de menciones
    "sector": [G.nodes[n].get("sector", "Otros") for n in G.nodes],
})

importantes = db.sql("""
    WITH nombres AS (
        SELECT lower(autor_handle) AS cuenta,
               any_value(regexp_extract(CONTENT, '^[^(]*\\(([^)]*)\\)', 1)) AS nombre
        FROM datos
        WHERE autor_handle IS NOT NULL
        GROUP BY 1
    )
        SELECT g.cuenta,
           'https://x.com/' || g.cuenta AS link,
           n.nombre, g.sector, g.conexiones, g.menciones,
           '' AS sector_asignado
    FROM grado g
    LEFT JOIN nombres n USING (cuenta)
    WHERE g.conexiones >= 10          -- mínimo de conexiones
       AND g.sector = 'Otros'         -- saco los 50 actores
    ORDER BY g.conexiones DESC
""").df()

#importantes.to_csv("cuentas_importantes.csv", index=False) esto era para clasificar cuentas pero ya no se usa




# %% exportar para el front  (genera front/datos.js, que lee front/index.html)
import json
import os

nombres = dict(db.sql("""
    SELECT lower(autor_handle), any_value(regexp_extract(CONTENT, '^[^(]*\\(([^)]*)\\)', 1))
    FROM datos WHERE autor_handle IS NOT NULL GROUP BY 1
""").fetchall())

# un registro por mención (autor -> cuenta mencionada), con el post, tipo y sentimiento
menciones = db.sql("""
    SELECT lower(trim(autor)) AS o, lower(trim(unnest(string_split(direccion, '|')))) AS d,
           url, tipo_interaccion AS t, sentimiento AS s
    FROM datosLimpios
    WHERE direccion IS NOT NULL AND direccion <> ''
""").df()

TIPO = {"retweet": "r", "respuesta": "p", "original": "o", "mencion": "m"}
SENT = {"Negative": 0, "Neutral": 1, "Positive": 2}
posts = {}
for o, d, url, t, s in menciones.itertuples(index=False):
    if o != d:
        posts.setdefault((o, d), []).append([url, TIPO.get(t, "m"), SENT.get(s, 1)])

sent_autor = {}   # sentimiento de lo que publica cada cuenta: [neg, neu, pos]
for a, s, n in db.sql("SELECT lower(trim(autor)), sentimiento, count(*) FROM datosLimpios GROUP BY 1, 2").fetchall():
    sent_autor.setdefault(a, [0, 0, 0])[SENT.get(s, 1)] += n

# posiciones fijas: el núcleo usa el mismo layout del gráfico; las componentes chicas van en un anillo alrededor
def abrir(x, y, e=0.6):   # abre el centro (los hubs quedan muy juntos): r -> r**e, sin cambiar el ángulo
    r = float(np.hypot(x, y))
    f = r ** (e - 1) if r else 1
    return float(x) * f, float(y) * f
fijas = {n: abrir(x, y) for n, (x, y) in pos.items()}
chicas = [c for c in nx.weakly_connected_components(G) if not c <= set(H)]
for i, c in enumerate(chicas):
    ang = 2 * np.pi * i / len(chicas)
    for n, (x, y) in nx.spring_layout(G.subgraph(c).to_undirected(), seed=42, scale=0.04).items():
        fijas[n] = (1.3 * np.cos(ang) + float(x), 1.3 * np.sin(ang) + float(y))

front = {
    "colores": colores,
    "nodos": [{
        "id": n, "nombre": nombres.get(n) or "", "sector": d["sector"], "cargo": d["cargo"],
        "rec": int(d["recibidas"]), "hec": int(d["hechas"]),                  # menciones (con peso)
        "gin": G.in_degree(n), "gout": G.out_degree(n),                       # cuentas distintas
        "cer": round(d["cercania"], 5), "int": round(d["intermediacion"], 5),
        "sent": sent_autor.get(n, [0, 0, 0]),
        "x": round(fijas[n][0], 4), "y": round(fijas[n][1], 4),
    } for n, d in G.nodes(data=True)],
    "aristas": [{"s": o, "t": t, "w": int(w), "p": posts.get((o, t), [])}
                for o, t, w in aristas[["origen", "destino", "weight"]].itertuples(index=False)],
}
os.makedirs("front", exist_ok=True)
with open("front/datos.js", "w", encoding="utf-8") as f:
    f.write("window.GRAFO = " + json.dumps(front, ensure_ascii=False, separators=(",", ":")) + ";")
