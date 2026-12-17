import numpy as np
import networkx as nx
import pandas as pd
import duckdb as db
import matplotlib.pyplot as plt

# %% carga
datos = pd.read_csv("Tablas/data.csv")
 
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
datosLimpios.to_csv("Tablas/DataLimpia.csv", index=False) 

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

importantes.to_csv("cuentas_importantes.csv", index=False) #exporto para clasificar de forma manual