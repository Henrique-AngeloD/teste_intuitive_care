import os
import re
import requests
import zipfile
import pandas as pd
from bs4 import BeautifulSoup
from io import BytesIO

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
RAW_DIR = os.path.join(PROJECT_ROOT, "data", "raw")
PROCESSED_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
FINAL_CSV = os.path.join(PROCESSED_DIR, "consolidado_despesas.csv")

BASE_URL = "https://dadosabertos.ans.gov.br/FTP/PDA/demonstracoes_contabeis/"
CADASTRO_BASE_URL = "https://dadosabertos.ans.gov.br/FTP/PDA/operadoras_de_plano_de_saude_ativas/"

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

# Função que procura os trimestres disponíveis
def get_available_quarters():
    print("Buscando trimestres disponíveis...")
    try:
        response = requests.get(BASE_URL, timeout=15)
        soup = BeautifulSoup(response.text, 'html.parser')
        years = [l.get('href').strip('/') for l in soup.find_all('a') if re.match(r'^\d{4}/$', l.get('href'))]
        years.sort(reverse=True)
        
        quarters = []
        for y in years:
            if len(quarters) >= 3: break
            try:
                r = requests.get(f"{BASE_URL}{y}/", timeout=15)
                s = BeautifulSoup(r.text, 'html.parser')
                files = [l.get('href') for l in s.find_all('a') 
                         if l.get('href').lower().endswith('.zip') and 'T' in l.get('href').upper()]
                files.sort(reverse=True)
                for f in files:
                    if len(quarters) >= 3: break
                    quarters.append({'url': f"{BASE_URL}{y}/{f}", 'year': y, 'filename': f})
            except: pass
        return quarters
    except: return []

# Função para baixar e extrair arquivos ZIP
def download_and_extract(info):
    print(f"Baixando: {info['filename']}")
    try:
        r = requests.get(info['url'], timeout=60)
        z = zipfile.ZipFile(BytesIO(r.content))
        paths = []
        for f in z.infolist():
            if f.filename.lower().endswith('.csv') and not f.filename.startswith('__'):
                z.extract(f, RAW_DIR)
                paths.append(os.path.join(RAW_DIR, f.filename))
        return paths
    except: return []
    
# Função para processar cada arquivo
def process_file(path, meta):
    print(f"Processando: {os.path.basename(path)}")
    try:
        extensao = os.path.splitext(path)[1].lower()
        
        # Identificação Automática do Formato
        if extensao == '.csv':
                df = pd.read_csv(path, sep=';', encoding='utf-8', dtype=str, on_bad_lines='skip')
        
        elif extensao in ['.xlsx', '.xls']:
            df = pd.read_excel(path, dtype=str)
            
        elif extensao == '.txt':
            # Tenta leular como CSV separado por tabulação ou ponto e vírg
            df = pd.read_csv(path, sep=None, engine='python', dtype=str, on_bad_lines='skip')
        
        else:
            print(f"Formato {extensao} não suportado.")
            return None
        
        # Transforma tudo em maiúsculas, remove aspas e espaços vazios
        df.columns = df.columns.str.replace('"', '').str.strip().str.upper()
        
        # Filtro Grupo Sinistros - Contas Inicadas com '41' (Definido pela própria ANS)
        if 'CD_CONTA_CONTABIL' not in df.columns: return None
        df = df[df['CD_CONTA_CONTABIL'].str.startswith('41', na=False)].copy()
        
        if df.empty: return None

        # Tratamento Numérico
        for col in ['VL_SALDO_INICIAL', 'VL_SALDO_FINAL']:
            if col in df.columns:
                df[col] = df[col].str.replace('"', '').str.replace(',', '.')
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)
            else:
                df[col] = 0.0
        
        df['ValorDespesas'] = df['VL_SALDO_FINAL'] - df['VL_SALDO_INICIAL']
        df['Trimestre'] = meta['filename'].split('T')[0][-1]
        df['Ano'] = meta['year']
        
        df['Trimestre'] = pd.to_numeric(df['Trimestre']).astype(int)
        df['Ano'] = pd.to_numeric(df['Ano']).astype(int)
        
        return df[['REG_ANS', 'Trimestre', 'Ano', 'ValorDespesas']]
    except Exception as e:
        print(f"Erro processamento: {e}")
        return None

# Função para baixar o cadastro de operadoras
def download_cadastro():
    try:
        r = requests.get(CADASTRO_BASE_URL, timeout=15)
        soup = BeautifulSoup(r.text, 'html.parser')
        link = next(a['href'] for a in soup.find_all('a') if 'cadop' in a['href'].lower())
        
        if not link.startswith('http'): link = CADASTRO_BASE_URL + link
            
        df = pd.read_csv(link, sep=';', encoding='utf-8', dtype=str, on_bad_lines='skip')

        df.columns = df.columns.str.replace('"', '').str.strip()
        
        rename = {
            'REGISTRO_OPERADORA': 'REG_ANS', 'Registro ANS': 'REG_ANS',
            'CNPJ': 'CNPJ', 'Razao_Social': 'RazaoSocial', 'Razão Social': 'RazaoSocial'
        }
        df.rename(columns=rename, inplace=True)
        
        df['CNPJ'] = df['CNPJ'].str.replace(r'\D', '', regex=True).str.zfill(14)
        return df[['REG_ANS', 'CNPJ', 'RazaoSocial']]
    except: return None

def main():
    qts = get_available_quarters()
    if not qts: return

    dfs = []
    print(f"Trimestres: {[q['filename'] for q in qts]}")
    
    for q in qts:
        for f in download_and_extract(q):
            res = process_file(f, q)
            if res is not None: dfs.append(res)
    
    if not dfs: 
        print("Sem dados.")
        return

    full = pd.concat(dfs, ignore_index=True)
    
    cad = download_cadastro()
    if cad is not None:
        full = pd.merge(full, cad, on='REG_ANS', how='left')

    # Remove registros onde o mesmo CNPJ aparece mais de uma vez no mesmo trimestre/ano
    full = full.drop_duplicates()
    mask_cnpj_valido = (full['CNPJ'] != '') & (full['CNPJ'] != 'nan')
    df_com_cnpj = full[mask_cnpj_valido].drop_duplicates(subset=['CNPJ', 'Trimestre', 'Ano'], keep='first')
    df_sem_cnpj = full[~mask_cnpj_valido]
    full = pd.concat([df_com_cnpj, df_sem_cnpj], ignore_index=True)
    
    cols_exatas = ['CNPJ', 'RazaoSocial', 'Trimestre', 'Ano', 'ValorDespesas']
    
    for c in cols_exatas: 
        if c not in full.columns: full[c] = None
            
    full['CNPJ'] = full['CNPJ'].astype(str).str.replace(r'\.0$', '', regex=True).replace('nan', '')
    full['RazaoSocial'] = full['RazaoSocial'].fillna('')
    
    full[cols_exatas].to_csv(FINAL_CSV, index=False, encoding='utf-8-sig', float_format='%.2f')
    
    print(f"SUCESSO! Arquivo CSV gerado: {FINAL_CSV}")

if __name__ == "__main__":
    main()