import pandas as pd
import requests

############################################# || Indicadores API World Bank || #############################################

URL = "https://data360api.worldbank.org/data360/metadata"

def get_dataset_ids(batch_size=100):
    """Obtiene la lista completa de datasetId disponibles en Data360"""
    all_ids = set()
    skip = 0

    while True:
        payload = {
            "query": f"&$select=series_description/database_id&$top={batch_size}&$skip={skip}"
        }
        response = requests.post(URL, json=payload)
        if response.status_code != 200:
            raise Exception(f"Error {response.status_code}: {response.text}")

        data = response.json()
        records = data.get("value", [])
        if not records:
            break

        for item in records:
            desc = item.get("series_description", {})
            db_id = desc.get("database_id")
            if db_id:
                all_ids.add(db_id)

        skip += batch_size

    return list(all_ids)

def get_indicators_for_dataset(dataset_id, batch_size=100):

    """Descarga todos los indicadores de un dataset específico"""
    all_records = []
    skip = 0
    query = f"&$filter=series_description/database_id eq '{dataset_id}'&$select=series_description/idno,series_description/name,series_description/definition_long,series_description/database_id, series_description/database_name, series_description/periodicity"

    while True:
        payload = {
            "query": f"{query}&$top={batch_size}&$skip={skip}"
        }
        response = requests.post(URL, json=payload)
        if response.status_code != 200:
            raise Exception(f"Error {response.status_code}: {response.text}")

        data = response.json()
        records = data.get("value", [])
        if not records:
            break

        for item in records:
            desc = item.get("series_description", {})
            all_records.append({
                "idno": desc.get("idno"),
                "name": desc.get("name"),
                "definition_long": desc.get("definition_long"),
                "database_id": desc.get("database_id"),
                "database_name": desc.get("database_name"),
                "periodicity": desc.get("periodicity")
            })

        skip += batch_size

    return pd.DataFrame(all_records)

if __name__ == "__main__":

    # 1. Obtener todos los datasetId disponibles
    dataset_ids = get_dataset_ids()
    print(f"Se encontraron {len(dataset_ids)} datasetId.")

    # 2. Recorrer cada datasetId y descargar sus indicadores
    all_dfs = []
    for ds in dataset_ids:
        print(f"Descargando indicadores de {ds}...")
        df = get_indicators_for_dataset(ds)
        if not df.empty:
            all_dfs.append(df)

    # 3. Concatenar todo en un único catálogo global
    full_catalog = pd.concat(all_dfs, ignore_index=True)

    # 4. Guardar en CSV
    full_catalog.to_csv("Catalogo_Bases_Indicadores.csv", index=False, encoding="utf-8")
    print(f"Catálogo global guardado. Total de indicadores: {len(full_catalog)}")