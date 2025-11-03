# Movies Preprocessing - MLflow + KaggleHub

Pipeline rápido para explorar e pré-processar o dataset **“9000 Movies Dataset”** (Kaggle), respondendo às questões e registrando artefatos no **MLflow**.
Aula: [MLOPS_02_2025/02-dados](https://github.com/verissimomanoel/MLOPS_02_2025/tree/main/02-dados)

## 1) Ambiente virtual (Python)

```bash
python3 -m venv venv
source venv/bin/activate
```

## 2) Instalar dependências

```bash
pip install -r requirements.txt
```


## 3) Executar

```bash
python main.py
```

O script executa:
* Download do dataset com **KaggleHub** e leitura do `mymoviedb.csv`.
* **(1)** Tamanho do dataset.
* **(2)** Quantidade de linhas.
* **(3)** Quantidade de colunas.
* **(4)** Tipos das variáveis (conversão de `Vote_Count`/`Vote_Average` para numéricas).
* **(5)** Filme com maior número de votos.
* **(6)** Filme com maior nota (desempate por número de votos).
* **(7)** Checagem e limpeza de nulos (remove sem `Title`/`Genre`).
* **(8)** Dummies para **gênero** (one‑hot) e **idioma**.
* **(9)** Normalização de `Popularity`, `Vote_Count`, `Vote_Average` com `MinMaxScaler`.
* **(10)** Registro de artefatos no **MLflow** (modelo, CSVs e metadados).

## 4) Visualizar no MLflow

Após rodar o script:
```bash
mlflow ui
```
