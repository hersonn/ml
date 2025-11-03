import os
import shutil
from pathlib import Path
import pandas as pd
import kagglehub
from sklearn.preprocessing import MinMaxScaler, MultiLabelBinarizer
import mlflow
import mlflow.sklearn
from mlflow.models.signature import infer_signature


def setup_tmp():
    folder_path = "tmp"

    # If the tmp folder exists, delete it
    if os.path.exists(folder_path):
        shutil.rmtree(folder_path)

    # Create a fresh directory
    os.makedirs(folder_path)
    print(f"Recreated directory: {os.path.abspath(folder_path)}")


def delete_tmp():
    folder_path = "tmp"

    if os.path.exists(folder_path):
        shutil.rmtree(folder_path)
        print(f"Deleted directory: {os.path.abspath(folder_path)}")


def download_dataset(dataset: str) -> str:
    # Set KAGGLEHUB_CACHE to the current directory
    os.environ["KAGGLEHUB_CACHE"] = os.path.join(os.getcwd(), "tmp")

    # Download dataset
    path = kagglehub.dataset_download(dataset)
    print("Path to dataset files:", path)

    return path


if __name__ == "__main__":

    # Create tmp directory
    setup_tmp()

    # Download dataset
    path = download_dataset("disham993/9000-movies-dataset")

    # Load dataset (ignoring overflow errors)
    dataset = pd.read_csv(
        os.path.join(path, "mymoviedb.csv"),
        engine="python",
        on_bad_lines="warn",
        encoding="utf-8",
    )

    # 1. Qual tamanho do DataSet?
    # ====================================================================
    tamanho = dataset.size
    print("\n1. Tamanho:", tamanho)

    # 2. Quantas linhas?
    # ====================================================================
    lines, columns = dataset.shape
    print("\n2. Linhas:", lines)

    # 3. Quantas colunas?
    # ====================================================================
    print("\n3. Colunas:", columns)

    # 4. Qual o tipo de variável de cada coluna?
    # ====================================================================
    dataset["Vote_Count"] = pd.to_numeric(dataset["Vote_Count"], errors="coerce")
    dataset["Vote_Average"] = pd.to_numeric(dataset["Vote_Average"], errors="coerce")
    print("\n4. Tipo de variáveis de cada coluna:\n", dataset.dtypes)

    # 5. Qual o filme com maior número de votações?
    # ====================================================================
    max_row = dataset.loc[dataset["Vote_Count"].idxmax()]
    print("\n5. Filme com maior número de votações:", max_row["Title"])

    # 6. Qual filme teve a maior nota (critério de desempate é o filme com mais votos)
    # ====================================================================
    best_movie = dataset.sort_values(
        by=["Vote_Average", "Vote_Count"],
        ascending=[False, False]
    ).iloc[0]
    print("\n6. Filme com maior nota:", best_movie["Title"])

    # 7. Existem valores nulos? Se sim, qual tratamento irá realizar? (Se não temos nome de algum filme, melhor nem considerar)
    # ====================================================================
    print("\n7.1. Valores nulos:")
    print(dataset.isnull().sum())

    print("\n7.2. Valores nulos removendo Title e Genre:")
    dataset = dataset.dropna(subset=["Title", "Genre"])
    print(dataset.isnull().sum())

    # 8. Transforme as variaveis categóricas de linguagem e genero em númericas (utilize dummy)
    # ====================================================================

    # Garantir lista de gêneros por filme
    dataset = dataset.copy()
    dataset["Genre"] = (
        dataset["Genre"]
        .fillna("")
        .astype(str)
        .str.split(",")
        .apply(lambda xs: [x.strip() for x in xs if x.strip() != ""])
    )

    # One-hot para gêneros (1 linha por filme)
    mlb = MultiLabelBinarizer()
    genre_onehot = pd.DataFrame(
        mlb.fit_transform(dataset["Genre"]),
        index=dataset.index,
        columns=[f"Genre_{g}" for g in mlb.classes_],
    )

    # Dummies para idioma (simples, 1 linha por filme)
    lang_onehot = pd.get_dummies(
        dataset["Original_Language"].fillna(""),
        prefix="Lang",
        drop_first=True,
        dtype=int,
    )

    # Concatena tudo mantendo 1 linha por filme
    dummies = pd.concat(
        [dataset.drop(columns=["Genre", "Original_Language"]), genre_onehot, lang_onehot],
        axis=1,
    )

    print("\n8. Variaveis categóricas de linguagem e genero em númericas:")
    print("Formato original:", dataset.shape)
    print("Formato após dummies:", dummies.shape)

    # 9. Normalize as variaveis numéricas
    # ====================================================================

    # Copiar o dataset
    normalized = dummies.copy()

    # Selecionar apenas colunas numéricas
    cols_to_normalize = ["Popularity", "Vote_Count", "Vote_Average"]

    # Garantir que existam no dataset
    cols_to_normalize = [c for c in cols_to_normalize if c in normalized.columns]

    # Normalizar
    scaler = MinMaxScaler()
    normalized[cols_to_normalize] = scaler.fit_transform(normalized[cols_to_normalize])

    print("\n9. Variaveis numéricas normalizadas:")
    print(normalized[cols_to_normalize].describe())

    normalized.to_csv("normalized_movies.csv", index=False)

    # 10. Armazene esses valores como um artefato dentro do MLFlow
    # ====================================================================

    # Setando o scaler um método predict para que o MLflow registre o flavor "python_function"
    class PredictableMinMaxScaler(MinMaxScaler):
        def predict(self, X):
            # Para transformadores, servir "predict" chamando transform é suficiente
            return self.transform(X)

    mlflow.set_experiment("movies-preprocessing")

    # Estatísticas das colunas normalizadas (sobre o resultado final)
    norm_stats = normalized[cols_to_normalize].describe().T  # count, mean, std, min, 25%, 50%, 75%, max

    with mlflow.start_run(run_name="dummies+normalize-and-log"):
        # ---------- Params úteis ----------
        mlflow.log_param("normalized_cols", ",".join(cols_to_normalize))
        mlflow.log_param("n_rows", int(len(normalized)))
        mlflow.log_param("n_features", int(normalized.shape[1]))

        # ---------- Recria um scaler "servível" (com predict) e ajusta nos dados NÃO normalizados ----------
        # Usar os valores originais nas colunas numéricas (antes da normalização)
        X_fit = dummies[cols_to_normalize].copy()
        scaler_pf = PredictableMinMaxScaler()
        scaler_pf.fit(X_fit)

        # Exemplo de entrada para servir (antes da transformação) e saída correspondente
        input_example = X_fit.head(5)
        after_df = pd.DataFrame(
            scaler_pf.transform(input_example),
            columns=cols_to_normalize,
            index=input_example.index,
        )

        # Assinatura coerente: entrada = DataFrame com colunas originais; saída = DataFrame escalonado
        signature = infer_signature(input_example, after_df)

        # ---------- Log do modelo (com flavor sklearn + python_function habilitado) ----------
        mlflow.sklearn.log_model(
            sk_model=scaler_pf,
            name="scaler",  # evita o aviso do artifact_path
            input_example=input_example,  # validação de serving vai passar
            signature=signature,
        )

        # ---------- Artefatos ----------
        outdir = Path("ml_artifacts")
        outdir.mkdir(exist_ok=True)

        # 1) Dataset final normalizado (CSV)
        csv_path = Path("tmp/movies_processed.csv")
        if not csv_path.exists():
            normalized.to_csv(csv_path, index=False, encoding="utf-8")
        mlflow.log_artifact(str(csv_path), artifact_path="data")

        # 2) Estatísticas das colunas normalizadas (CSV)
        stats_path = outdir / "normalized_stats.csv"
        norm_stats.to_csv(stats_path, encoding="utf-8")
        mlflow.log_artifact(str(stats_path), artifact_path="stats")

        # 3) Metadados (JSON) — lista de colunas, quais foram normalizadas e dimensões
        mlflow.log_dict(
            {
                "all_columns": normalized.columns.tolist(),
                "normalized_columns": cols_to_normalize,
                "n_rows": int(len(normalized)),
                "n_features": int(normalized.shape[1]),
            },
            artifact_file="metadata/columns.json",
        )

    print("Artefatos registrados no MLflow (experimento: 'movies-preprocessing').")

    # Delete tmp directory
    delete_tmp()
