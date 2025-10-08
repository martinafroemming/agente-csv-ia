import pandas as pd

current_df = None
current_filename = None

def carregar_csv(caminho_arquivo: str) -> str:
    global current_df, current_filename
    try:
        current_df = pd.read_csv(caminho_arquivo)
        current_filename = caminho_arquivo.split('/')[-1].split('\\')[-1]
        return f"CSV carregado com sucesso: {current_df.shape[0]} linhas e {current_df.shape[1]} colunas."
    except Exception as e:
        return f"Erro ao carregar CSV: {str(e)}"

def obter_info_basica() -> dict:
    if current_df is None:
        return {"erro": "Nenhum DataFrame carregado"}
    
    info = {
        "linhas": current_df.shape[0],
        "colunas": current_df.shape[1],
        "nomes_colunas": list(current_df.columns),
        "tipos_dados": current_df.dtypes.astype(str).to_dict(),
        "valores_nulos": current_df.isnull().sum().to_dict(),
        "estatisticas": current_df.describe().to_dict()
    }
    return info

