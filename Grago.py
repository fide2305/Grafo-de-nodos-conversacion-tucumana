# ============================================================================
# Qué hace este script, en pocas palabras:
#   1. Lee las publicaciones de X exportadas de Brandwatch.
#   2. Arma una red: cada cuenta es un nodo, y si A menciona a B hay una línea A -> B.
#   3. Calcula qué tan importante es cada cuenta (cuánto la mencionan, si es "puente", etc.).
#   4. Dibuja el gráfico (grafo.png) y exporta todo a front/datos.js para la web.
# Se corre por bloques (las celdas "# %%" son las secciones de Spyder / VS Code).
# ============================================================================
import numpy as np                # cuentas matemáticas (raíces, ángulos, percentiles)
import networkx as nx             # arma la red y calcula las métricas de importancia
import pandas as pd               # tablas (leer los CSV)
import duckdb as db               # permite hacer consultas SQL sobre las tablas de pandas
import matplotlib.pyplot as plt   # dibuja el gráfico

# %% carga
# la genera Tablas/limpieza.py a partir de los exports de Brandwatch: una fila por publicación
# (cuenta_autor, nombre_autor, sentimiento, cuentas_mencionadas, url_post, etc.)
datosLimpios = pd.read_csv("Tablas/DataLimpia.csv")
                                                     # (las autoimenciones ya vienen descartadas de acá)

# %% sectores y colores
# Diccionario "cuenta -> espacio político" de los actores con cargo (políticos, funcionarios).
# Las claves van en minúscula y sin @. Estar acá = contorno dorado en el gráfico.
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
# Es el mismo tipo de diccionario que arriba, pero para militantes, medios y cuentas de apoyo.
# Para sumar una cuenta nueva: agregar una línea  "handle_en_minuscula": "Espacio",
# (el espacio tiene que existir en `colores`, más abajo). Cualquier cuenta que no esté en
# ninguno de los dos diccionarios queda como "Otros" (gris).
clasificadas = {
    # Peronismo (apoyo): militantes / bots / apoyadores del peronismo
    "tucumanismo": "Peronismo (apoyo)",
    "beracocheacacho": "Peronismo (apoyo)",
    "sancheztuc1979": "Peronismo (apoyo)",
    "ruspolieduardo": "Peronismo (apoyo)",
    "andrea_tucu": "Peronismo (apoyo)",
    "miguelgeorgiou": "Peronismo (apoyo)",
    "rosdeln": "Peronismo (apoyo)",
    "eloyseul": "Peronismo (apoyo)",
    "nachont": "Peronismo (apoyo)",
    "blancanorte": "Peronismo (apoyo)",
    "helenasur_dele": "Peronismo (apoyo)",
    "eliromanok": "Peronismo (apoyo)",
    "camiladilecce": "Peronismo (apoyo)",
    "ale_ok1805": "Peronismo (apoyo)",
    "ejaldodeperon": "Peronismo (apoyo)",
    "changuitotuc": "Peronismo (apoyo)",
    "jaldo2027": "Peronismo (apoyo)",
    "tomasgonzapvj": "Peronismo (apoyo)",
    "veradsol": "Peronismo (apoyo)",
    "noelia1958ok": "Peronismo (apoyo)",
    "nataliotucuok": "Peronismo (apoyo)",
    "salvadormaria77": "Peronismo (apoyo)",
    "fattyrose1989": "Peronismo (apoyo)",
    "kaira_hayek": "Peronismo (apoyo)",
    "nadiapazs": "Peronismo (apoyo)",
    "hugolandiniok": "Peronismo (apoyo)",
    "ceferinojul": "Peronismo (apoyo)",
    "isa_rkive": "Peronismo (apoyo)",
    "chachoacosta87": "Peronismo (apoyo)",
    "hinojosapjose": "Peronismo (apoyo)",
    "cardolohernan": "Peronismo (apoyo)",
    "violetaweber": "Peronismo (apoyo)",
    "nahuelr0sales": "Peronismo (apoyo)",
    "aliciarobles_70": "Peronismo (apoyo)",
    "sevanalpingo": "Peronismo (apoyo)",
    "pablotrot": "Peronismo (apoyo)",
    "clauditook1": "Peronismo (apoyo)",
    "matoscar87": "Peronismo (apoyo)",
    "riosguadaok": "Peronismo (apoyo)",
    "ramongonzawowf": "Peronismo (apoyo)",
    "maritoalvarez85": "Peronismo (apoyo)",
    "daniferrer0k": "Peronismo (apoyo)",
    "saracohenok": "Peronismo (apoyo)",
    "gabrieljuarz17": "Peronismo (apoyo)",
    "jorgem4rti": "Peronismo (apoyo)",
    "anabelalivi": "Peronismo (apoyo)",
    "rossanalovers_": "Peronismo (apoyo)",
    "ferrubelu": "Peronismo (apoyo)",
    "peronistacomu": "Peronismo (apoyo)",
    "paook88": "Peronismo (apoyo)",
    "maxsegovi": "Peronismo (apoyo)",
    "brauramirez_": "Peronismo (apoyo)",
    "gastonbferro": "Peronismo (apoyo)",
    "biancciok": "Peronismo (apoyo)",
    "drrojasdaniel": "Peronismo (apoyo)",
    "sosa_romeokk": "Peronismo (apoyo)",
    "tamurivas": "Peronismo (apoyo)",
    "urriagavaleria": "Peronismo (apoyo)",
    "marianritzz": "Peronismo (apoyo)",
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
    "tucu_peronista": "Peronismo (apoyo)",
    "fabriciomolinaf": "Peronismo (apoyo)",
    # LLA (apoyo): militantes / bots / apoyadores de LLA
    "rickgraciebjj": "LLA (apoyo)",
    "ayodelacroix": "LLA (apoyo)",
    "karinamileiok": "LLA (apoyo)",
    "agustinisa8": "LLA (apoyo)",
    "aguantemileii": "LLA (apoyo)",
    "ruthoscari": "LLA (apoyo)",
    "julio_banegas": "LLA (apoyo)",
    "gabrielrog777": "LLA (apoyo)",
    "gonzalitonou": "LLA (apoyo)",
    "ofv81": "LLA (apoyo)",
    "josemacome": "LLA (apoyo)",
    "elralenoliberal": "LLA (apoyo)",
    "elmalevooficial": "LLA (apoyo)",
    "caasaf": "LLA (apoyo)",
    "marianauriburu1": "LLA (apoyo)",
    "libresxtucuman": "LLA (apoyo)",
    "herreraivanraul": "LLA (apoyo)",
    "anomalomusic": "LLA (apoyo)",
    "jo_zarate": "LLA (apoyo)",
    "lucianomatiasc2": "LLA (apoyo)",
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
    "normas36736": "LLA (apoyo)",
    "drz073": "LLA (apoyo)",
    "lukasmartin81": "LLA (apoyo)",
    "tucxderecha" : "LLA (apoyo)",
    # Medios: medios de comunicación y periodistas
    "infonoroesteya": "Medios",
    "limonazo_ok": "Medios",
    "changonewsok": "Medios",
    "el_pulsofederal": "Medios",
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

# Color de cada espacio, en formato hexadecimal. Lo usan tanto el gráfico como la web.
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
# Una "arista" es una línea del grafo: de qué cuenta (origen) a qué cuenta (destino) va la mención.
# La columna `cuentas_mencionadas` puede traer varias cuentas separadas por "|" (un post que menciona a
# varios), así que primero se separan: queda una fila por cada mención.
# Después se cuenta cuántas veces se repite cada par:
#   weight    = cantidad de menciones (más menciones = línea más gruesa, cuentas más cerca)
#   distancia = 1/weight, la inversa: más menciones = más "cerca". La usan las métricas de abajo.
aristas = db.sql("""
    WITH m AS (
        SELECT lower(trim(cuenta_autor)) AS origen,
               lower(trim(unnest(string_split(cuentas_mencionadas, '|')))) AS destino
        FROM datosLimpios
        WHERE cuentas_mencionadas IS NOT NULL AND cuentas_mencionadas <> ''
    )
    SELECT origen, destino,
           count(*)      AS weight,
           1.0 / count(*) AS distancia
    FROM m
    WHERE origen <> destino   -- red de seguridad: ignora una cuenta que se menciona a sí misma
    GROUP BY origen, destino
    ORDER BY weight DESC, origen, destino   -- desempate fijo: el layout sale igual en cada corrida
""").df()

# %% grafo
# Se crea el grafo a partir de la tabla de aristas. DiGraph = "dirigido": importa quién
# menciona a quién (A -> B no es lo mismo que B -> A).
G = nx.from_pandas_edgelist(
    aristas, source="origen", target="destino",
    edge_attr=["weight", "distancia"],
    create_using=nx.DiGraph,
)

# A cada cuenta (nodo) se le agregan datos propios: espacio, color y cuántas menciones recibe/hace.
for n in G.nodes:
    # busca primero entre los actores con cargo, después entre los clasificados, y si no está, "Otros"
    s = sector.get(n) or clasificadas.get(n, "Otros")
    G.nodes[n]["cargo"] = n in sector      # político / gobernador / con cargo -> contorno dorado
    G.nodes[n]["sector"] = s
    G.nodes[n]["color"] = colores[s]
    G.nodes[n]["recibidas"] = G.in_degree(n, weight="weight")   # menciones que recibe
    G.nodes[n]["hechas"] = G.out_degree(n, weight="weight")     # menciones que hace

# %% metricas
# Cuatro medidas de "importancia" de cada cuenta, que se guardan en el nodo:
#   grado_in       : qué parte del resto de las cuentas la menciona (popularidad)
#   grado_out      : a qué parte del resto menciona ella (actividad)
#   cercania       : qué tan fácil le resulta a las demás llegar a ella siguiendo menciones
#   intermediacion : cuántos caminos entre otras cuentas pasan por ella (rol de "puente")
nx.set_node_attributes(G, nx.in_degree_centrality(G), "grado_in")
nx.set_node_attributes(G, nx.out_degree_centrality(G), "grado_out")
nx.set_node_attributes(G, nx.closeness_centrality(G, distance="distancia"), "cercania")
nx.set_node_attributes(G, nx.betweenness_centrality(G, weight="distancia"), "intermediacion")

# %% grafico
# Se grafica solo la componente más conectada: el "bloque principal" de cuentas que están
# unidas entre sí. Las cuentas aisladas o en grupitos chicos quedan afuera del PNG
# (más abajo se ubican igual en la web).
H = G.subgraph(max(nx.weakly_connected_components(G), key=len))

# Posición de cada cuenta en el plano. spring_layout simula resortes: todas las cuentas se
# repelen, y las que se mencionan quedan unidas (más menciones = más cerca).
#   k          : distancia ideal entre cuentas. Más alto = nodos más separados.
#   iterations : cuántas veces se acomoda; más iteraciones = resultado más estable.
#   seed       : punto de partida fijo, para que el dibujo salga igual en cada corrida.
pos = nx.spring_layout(H.to_undirected(), weight="weight", k=6 / len(H) ** 0.5 * 5, iterations=500, seed=42)

tam = [4 + H.nodes[n]["recibidas"] ** 0.5 * 6 for n in H]   # tamaño: crece con las menciones recibidas
col = [H.nodes[n]["color"] for n in H]                       # color según el espacio

fig, ax = plt.subplots(figsize=(22, 16))
# primero las líneas (transparentes, para que no tapen); el grosor crece con la cantidad de menciones
nx.draw_networkx_edges(H, pos, ax=ax, alpha=0.15, arrows=False,
                       width=[0.3 + H[u][v]["weight"] * 0.2 for u, v in H.edges])
DORADO = "#d4a017"
idx = {n: i for i, n in enumerate(H)}   # posición de cada cuenta en la lista `tam`
nl = [n for n in H if not H.nodes[n]["cargo"]]   # cuentas sin cargo: se dibujan primero
cl = [n for n in H if H.nodes[n]["cargo"]]      # político / con cargo, se dibujan arriba
nx.draw_networkx_nodes(H, pos, ax=ax, nodelist=nl, node_size=[tam[idx[n]] for n in nl],
                       node_color=[H.nodes[n]["color"] for n in nl], linewidths=0.3, edgecolors="white")
# redondel dorado = un círculo dorado más grande detrás del nodo (así no tapa el color)
nx.draw_networkx_nodes(H, pos, ax=ax, nodelist=cl, node_size=[tam[idx[n]] * 1.6 + 25 for n in cl],
                       node_color=DORADO, linewidths=0)
nx.draw_networkx_nodes(H, pos, ax=ax, nodelist=cl, node_size=[tam[idx[n]] for n in cl],
                       node_color=[H.nodes[n]["color"] for n in cl], linewidths=0)
# leyenda: un punto por cada espacio + el borde dorado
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

# tabla con todos los datos de cada cuenta (una fila por cuenta), útil para explorar en Spyder
ads = pd.DataFrame.from_dict(dict(G.nodes(data=True)), orient="index").rename_axis("cuenta")

# %% CSV de cuentas más importantes
# Resumen por cuenta: con cuántas cuentas distintas se conecta y cuántas menciones suma en total
grado = pd.DataFrame({
    "cuenta": [n for n in G.nodes],
    "conexiones": [G.degree(n) for n in G.nodes],                     # cuentas distintas
    "menciones": [G.degree(n, weight="weight") for n in G.nodes],     # total de menciones
    "sector": [G.nodes[n].get("sector", "Otros") for n in G.nodes],
})

# Cuentas sin clasificar con muchas conexiones: candidatas a revisar a mano y sumar a `clasificadas`.
importantes = db.sql("""
    WITH nombres AS (
        SELECT lower(trim(cuenta_autor)) AS cuenta, any_value(nombre_autor) AS nombre
        FROM datosLimpios
        WHERE cuenta_autor IS NOT NULL
        GROUP BY 1
    )
    SELECT g.cuenta,
           'https://x.com/' || g.cuenta AS link,
           n.nombre, g.sector, g.conexiones, g.menciones,
           '' AS sector_asignado
    FROM grado g
    LEFT JOIN nombres n USING (cuenta)
    WHERE g.conexiones >= 10          -- mínimo de conexiones
      AND g.sector = 'Otros'          -- solo las que todavía no tienen espacio asignado
    ORDER BY g.conexiones DESC
""").df()
importantes.to_csv("Tablas/cuentas_importantes.csv", index=False)   # para clasificar de forma manual

# %% exportar para el front  (genera front/datos.js, que lee front/index.html)
import json
import os

# Nombre visible de cada cuenta (el texto entre paréntesis al inicio del post: "handle (Nombre)@...")
nombres = dict(db.sql("""
    SELECT lower(trim(cuenta_autor)), any_value(nombre_autor)
    FROM datosLimpios WHERE cuenta_autor IS NOT NULL GROUP BY 1
""").fetchall())

# un registro por mención (autor -> cuenta mencionada), con el post, tipo y sentimiento
menciones = db.sql("""
    SELECT lower(trim(cuenta_autor)) AS o, lower(trim(unnest(string_split(cuentas_mencionadas, '|')))) AS d,
           url_post, tipo_interaccion AS t, sentimiento AS s
    FROM datosLimpios
    WHERE cuentas_mencionadas IS NOT NULL AND cuentas_mencionadas <> ''
""").df()

# Se abrevian los textos para que el archivo que lee la web pese menos:
TIPO = {"retweet": "r", "respuesta": "p", "original": "o", "mencion": "m"}
SENT = {"Negative": 0, "Neutral": 1, "Positive": 2}   # el número es la posición en [neg, neu, pos]
# posts[(A, B)] = lista de posts en los que A mencionó a B -> [link, tipo, sentimiento].
# Es lo que la web muestra al abrir "posts" dentro de una mención.
posts = {}
for o, d, url, t, s in menciones.itertuples(index=False):
    if o != d:
        posts.setdefault((o, d), []).append([url, TIPO.get(t, "m"), SENT.get(s, 1)])

# Cuántos posts negativos / neutrales / positivos publicó cada cuenta (es el tono de lo que
# ELLA dice, no de lo que dicen de ella). Se cuenta por cuenta y por sentimiento.
sent_autor = {}   # sentimiento de lo que publica cada cuenta: [neg, neu, pos]
for a, s, n in db.sql("SELECT lower(trim(cuenta_autor)), sentimiento, count(*) FROM datosLimpios GROUP BY 1, 2").fetchall():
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
    # `c` es un set y su orden cambia entre corridas: se arma el subgrafo con los nodos en el orden
    # fijo de G, así la semilla parte siempre del mismo lugar y el grupo no se mueve.
    sub = nx.Graph()
    sub.add_nodes_from(n for n in G if n in c)
    sub.add_edges_from(G.subgraph(c).to_undirected().edges(data=True))
    for n, (x, y) in nx.spring_layout(sub, seed=42, scale=0.04).items():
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
