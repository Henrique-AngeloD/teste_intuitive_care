import pandas as pd
import os
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

INPUT_FILE = os.path.join(PROJECT_ROOT, "data", "processed", "consolidado_despesas.csv")
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "data", "processed", "despesas_agregadas.csv")
OUTPUT_OPERADORAS = os.path.join(PROJECT_ROOT, "data", "processed", "operadoras_limpas.csv")

URL_CADASTRO = "https://dadosabertos.ans.gov.br/FTP/PDA/operadoras_de_plano_de_saude_ativas/Relatorio_cadop.csv"

# Função para validar CNPJ
def validar_cnpj_algoritmo(cnpj):
    cnpj = re.sub(r'\D', '', str(cnpj)).zfill(14)
    if len(cnpj) != 14 or len(set(cnpj)) == 1: 
        return False
    for i in [12, 13]:
        pesos = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2] if i == 12 else [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma = sum(int(cnpj[j]) * pesos[j] for j in range(i))
        resto = soma % 11
        digito = 0 if resto < 2 else 11 - resto
        if int(cnpj[i]) != digito: 
            return False
    return True

# Função para baixar e limpar o cadastro de operadoras
def download_e_limpar_cadastro():
    try:
        df = pd.read_csv(URL_CADASTRO, sep=';', encoding='utf-8', on_bad_lines='skip', dtype=str)

        df.columns = df.columns.str.replace('"', '').str.strip()
        
        mapa_colunas = {
            'CNPJ': 'CNPJ',
            'UF': 'UF',
            'Modalidade': 'Modalidade',
            'Razao_Social': 'RazaoSocial',
            'REGISTRO_OPERADORA': 'RegistroANS'
        }
        df.rename(columns=mapa_colunas, inplace=True)
        
        df['CNPJ'] = df['CNPJ'].str.replace(r'\D', '', regex=True).str.zfill(14)
        
        # Validação e Remoção de duplicatas
        df = df[df['CNPJ'].apply(validar_cnpj_algoritmo)].copy()
        df = df.drop_duplicates(subset=['CNPJ'], keep='first')
        
        df_operadoras = df[['CNPJ', 'RegistroANS', 'RazaoSocial', 'Modalidade', 'UF']].copy()
        df_operadoras.to_csv(OUTPUT_OPERADORAS, index=False, encoding='utf-8-sig')
        
        return df_operadoras
    except Exception as e:
        print(f"Erro ao preparar cadastro: {e}")
        return None

def main():
    
    if not os.path.exists(INPUT_FILE):
        print(f"Erro: Execute o primeiro script.")
        return
    
    df = pd.read_csv(INPUT_FILE, dtype={'CNPJ': str, 'Trimestre': str, 'Ano': int}, encoding='utf-8-sig')
    
    df_cad = download_e_limpar_cadastro()
    
    if df_cad is not None:
        # Normalização dos valores
        df['CNPJ'] = df['CNPJ'].str.replace(r'\D', '', regex=True).str.zfill(14)
        df['ValorDespesas'] = pd.to_numeric(df['ValorDespesas'], errors='coerce').fillna(0).abs()
        
        # Join
        df_final = pd.merge(df, df_cad, on='CNPJ', how='left')
        
        # Tratamento de Nulos para consistência
        df_final['RazaoSocial_y'] = df_final['RazaoSocial_y'].fillna(df_final['RazaoSocial_x']) # Recupera nome do primeiro script se faltar no cadastro
        df_final['RazaoSocial'] = df_final['RazaoSocial_y'].fillna('OPERADORA NÃO ENCONTRADA')
        df_final['UF'] = df_final['UF'].fillna('ND')
        df_final['Modalidade'] = df_final['Modalidade'].fillna('NÃO INFORMADO')
        df_final['RegistroANS'] = df_final['RegistroANS'].fillna('000000')

        agg_df = df_final.groupby(['RazaoSocial', 'UF', 'Modalidade', 'RegistroANS'], dropna=False)['ValorDespesas'].agg(
            ValorTotal='sum',
            MediaTrimestral='mean',
            DesvioPadrao='std'
        ).reset_index().fillna(0)
        
        # Ordenação por ValorTotal (Maior para Menor)
        agg_df = agg_df.sort_values(by='ValorTotal', ascending=False).round(2)
        
        agg_df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig', float_format='%.2f')
        
        print(f"Agregação concluída: {OUTPUT_FILE}")
    else:
        print("Operação abortada devido a falha no cadastro.")

if __name__ == "__main__":
    main()