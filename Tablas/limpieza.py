import numpy as np
import networkx as nx
import pandas as pd
import duckdb as db
import matplotlib.pyplot as plt

# %% carga
datos1 = pd.read_csv("Tablas/Data 1.csv")
datos2 = pd.read_csv("Tablas/Data 2.csv")
datos3 = pd.read_csv("Tablas/Data 3.csv")
datos4 = pd.read_csv("Tablas/Data 4.csv")
#Son varios csv porque brandwatch solo deja bajar de a 10000 menciones

# Se apilan en una sola tabla. BY NAME empareja las columnas por nombre (no por posición).
# UNION (sin ALL) descarta las filas idénticas: los exports se pisan en los bordes y
# la misma mención puede venir en dos archivos.
datos = db.sql("""
    SELECT * FROM datos1
    UNION BY NAME
    SELECT * FROM datos2
    UNION BY NAME
    SELECT * FROM datos3
    UNION BY NAME
    SELECT * FROM datos4
""").df()

# %% limpieza
# Una fila por publicación, con nombres en castellano y cada dato en su formato.
datosLimpios = db.sql(r"""
    SELECT
        lower(trim(autor_handle))                              AS cuenta_autor,        -- handle sin @, en minúscula
        regexp_extract(TITLE, '^[^(]*\(([^)]*)\)', 1)          AS nombre_autor,        -- nombre visible en X: "handle (Nombre)@..."
        strptime(TIMESTAMP, '%d/%m/%Y, %H:%M:%S')              AS fecha_hora,
        SENTIMENT                                              AS sentimiento,         -- Positive / Neutral / Negative
        "MENTION TYPE"                                         AS tipo_publicacion,    -- post / share / reply (de Brandwatch)
        tipo_interaccion,                                                              -- original / retweet / respuesta / mencion
        direccion                                              AS cuentas_mencionadas, -- separadas por " | "
        direccion_principal                                    AS cuenta_mencionada_principal,
        negritas_cuentas                                       AS cuentas_resaltadas,
        negritas                                               AS terminos_resaltados,
        texto_cortado = 'si'                                   AS texto_truncado,
        TITLE                                                  AS texto,
        regexp_extract(all_links, 'https?://(?:twitter|x)\.com/\w+/status(?:es)?/\d+', 0) AS url_post,   -- link a la publicación
        url                                                    AS url_enlace           -- primer link que trae el texto (t.co)
    FROM datos
""").df()
datosLimpios.to_csv("Tablas/DataLimpia.csv", index=False)

# La lista de cuentas importantes se arma en Grago.py: necesita `grado`, que sale del grafo.
