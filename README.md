# TESTE - Intuitive Care

Para a execução deste teste optei por utilizar Python, pois já conhecia a biblioteca pandas, que é muito útil para tratamento de dados, e PostgreSQL.

## Tópico 1
O script referente ao tópico 1, que trata da integração com api pública da ANS é o processamento_api.py.

### Passos para executar o script:
1. Crie o ambiente virtual: `python -m venv venv`
2. Ative o ambiente 
    * Windows: `venv\Scripts\activate`
    * Linux/Mac: `source venv/bin/activate`
3. Instale as dependências: `pip install pandas requests beautifulsoup4 openpyxl`
4. Execute o comando: `python scripts/processamento_api.py`

Os passos 1,2 e 3 são essenciais para execução dos dois scritps python gerados.

### Explicação processamento de dados:
Optei por processar os arquivos um de cada vez em vez de tentar ler todos ao mesmo tempo, fiz isso por conta do tamanho dos arquivos, se eu tentasse carregar tudo de uma vez, o computador poderia ficar muito lento ou até travar, fazendo um por um, o programa roda de forma mais leve.

### Tratamento de inconsistências:
Para os CNPJs duplicados optei por remover registros duplicados de uma mesma operadora no mesmo período, o que trasmaior precisão dos dados, pode ser que uma empresa apareça com nomes diferentes em trimestres distintos, se eu não removesse essas duplicatas, os cálculos de despesas no banco de dados poderiam ficar somados errado, mostrando valores maiores do que a realidade.

Para os valores zerados ou negativos optei por manter os valores negativos para representar corretamente o valor final, uma vez que esses valores podem ser estornos ou devoluções de dinheiro que são maiores do que o valor gasto em novas despesas, como o script calcula a variação do saldo entre o início e o fim do trimestre, manter esses números garante que o resultado final reflita o que a operadora movimentou, e permite rastrear caso seja necessário, farei o tratamento desse valor negativo na etapa 2.

Para as datas optei por uma abordagem onde eu extrai o ano e trimestre a partir do nome do arquivo, assim por mais que existam diferentes representações de datas dentro do arquivo conseguirei manter a consistência a partir do padrão do nome, definido pela ans, o que também facilitou na hora de preencher as colunas TRIMESTRE e ANO no novo arquivo que seria gerado.


## Tópico 2
O script referente ao tópico 2, que trata da transformação e validação dos dados é o transformacao_dados.py, para executar basta usar o comando: `python scripts/transformacao_dados.py`

### Validação de dados
Utilizei um algoritmo de Módulo 11 para validar os dígitos verificadores, registros com CNPJ inválido ou Razão Social vazia foram descartados, pois preferi remover uma pequena parcela de dados duvidosos do que poluir as estatísticas do relatório final.

Para os valores negativos aqui optei por utilizar o valor absoluto, pois para cálculos de média e desvio padrão, precisamos medir a magnitude das movimentações, se  fossem mantidos valores negativos eles "anulariam" despesas reais, camuflando o verdadeiro volume financeiro movimentado pelas operadoras.

### Enriquecimento de Dados:
Optei por manter apenas o primeiro registro de CNPJ encontrado, isso garante que o Join não gere duplicação de valores no arquivo final.

Optei pelo Left Join entre as despesas e o cadastro, preenchendo lacunas com 'ND' (Não Definido) ou 'OPERADORA NÃO ENCONTRADA', pois se usássemos um Inner Join, deletaríamos despesas de operadoras que não estão mais no cadastro "Ativo", com o Left Join, garantimos que 100% do dinheiro movimentado seja contabilizado, mesmo que a operadora tenha mudado de status recentemente.

Filtrei o cadastro para manter apenas um registro por CNPJ antes do cruzamento., isso evita ter uma explosão de linha, assim garante a precisão matemática dos totais.

### Agregação com múltiplas estratégias:
Utilizei o método de ordenação nativo Pandas (sort_values), para o volume de dados atual (3 trimestres), o Pandas consegue resolver bem a um custo computacional baixo.


## Tópico 3
Para rodar os scripts segui os passos:
- setei uma variável para não ter que ficar digitando a senha: $env:PGPASSWORD = 'postgres'
- `psql -U postgres -c "CREATE DATABASE desafio_intuitive;"`
- `psql -U postgres -d desafio_intuitive -f scripts/criacao_tabelas.sql`
- `psql -U postgres -d desafio_intuitive -f scripts/importacao_dados.sql`
- `psql -U postgres -d desafio_intuitive -f scripts/queries_analiticas.sql`

### Tarefas de código:
Optei pela opção B (Tabelas normalizadas separadas), por conta da quantidade de linhas a normalização vai reduzir a redundância de dados, o que economiza espaço e torna as consultas mais rápidas.

Já sobre os tipos de dados, em relação aos valores monetário optei por utilizar valores DECIMAL, uma vez que FLOAT pode gerar erros de arredondamento em cálculos financeiros. Em relação as datas optei por utilizar o tipo DATA, pois permiti utilizar funções automáticas do PostgreSQL, o que otimiza performance de ordenação e simplifica queries analíticas, aqui foi necessário utilizar uma tabela auxiliar para transformar os campos ANO e TRIMESTRE, que são inteiros, para o tipo DATA.

### Queries de importação:
Durante a importação do consolidado, identifiquei registros com CNPJ nulo (provenientes de operadoras não encontradas no cadastro ativo), optei por naão cololar a restrição NOT NULL na coluna no banco de dados, conforme definido na análise Tópico 2, priorizei a integridade do volume financeiro, as strings numéricas foram limpas via REPLACE, e para as datas como dados brutos utilizam Ano e Trimestre, utilizei uma tabela stg_consolidado para realizar a transformação, normalizando os períodos para o primeiro dia do trimeste e salvando no formato DATA.


### Queries analíticas:
- Querie 1:
UNIMED TRÊS PONTAS - COOPERATIVA DE TRABALHO MÉDICO,<br>
UNIMED DO EST. DO RJ FEDERAÇÃO EST. DAS COOPERATIVAS MÉDICAS,<br>
COOPERATIVA CENTRAL UNIMED DE COOPERATIVAS DE ASSISTÊNCIA À SAÚDE DO RIO GRANDE DO SUL LTDA.,<br>
UNIMED ALTO SÃO FRANCISCO COOPERATIVA DE TRABALHO MÉDICO ,<br>
UNIMED DO ESTADO DO PARANÁ FEDERAÇÃO ESTADUAL DAS COOPERATIVAS MÉDICAS.
 <br>
 Para tratar operadoras com dados incompletos entre os trimestres, adotei a estratégia de filtragem de base ativa para essa querie, considerei apenas operadoras que possuíam despesas registradas no período inicial de comparação, se eu simplesmente ignorasse as operadoras com dados faltando, poderia perder operadoras importantes que estão no banco mas tiveram trimestres "vazios".

 - Querie 2: 
 SP | 44223895250.17, RJ | 29294125084.87, DF | 10715043552.25, MG | 10389508790.45, CE |  7950115732.22, com a respectiva média de despesas por operadora: 172077413.42 | 464986112.46 | 630296679.54 | 100869017.38 | 467653866.60

 - Queries 3: 
104 operadoras, para a resolução da querie 3, optei pela abordagem de CTEs, a legibilidade é simples, pois segue uma lógica de passo a passo, mudar critérios aqui é simples, por exemplo, se o critério da média mudar, basta modificar uma linha, acredito que em questão de performance essa abordagem seja satisfatória, além de que os índices criados ajudam aqui.


## Tópico 4
### Como executar o backend:
1. Certifique-se de que o banco de dados está rodando.
2. Entre na pasta: `cd backend`
3. Instale as dependências: `pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic`
4. Inicie o servidor: `uvicorn backend.main:app --reload`

### Como executar o Frontend:
1. Entre na pasta: `cd frontend`
2. Instale as dependências: `npm install`
3. Execute: `npm run dev`

### Escolha do framework:
Escolhi utilizar FastAPI, por conta da sua alta performance e a geração automática de documentação, o que facilita a manutenção.

### Estratégia de paginação:
Optei pela opção A (Offset-based) pois o volume de dados das operadoras da ANS, embora relevante, não atinge a escala onde o custo de performance do OFFSET justificaria a complexidade adicional de um Cursor-based.

### Caches vs queries:
Optei pela opção C (Pré-calcular), como as despesas são atualizadas a cada trimestre, uma vez processados, eles não sofrem alterações frequentes, achei mais eficiente ler os resultados da tabela despesas_agregadas do que reprocessar tudo em cada requisição.

### Estrutura de resposta da API:
Optei pela opção B (Dados + Metadados), foi escolhida para facilitar o desenvolvimento do frontend em Vue.js, o cálculo do total de páginas é feito no servidor isso permite que o componente de paginação seja renderizado dinamicamente sem que o cliente precise baixar todos os registros.

### Estratégia de busca:
Optei pela opção A (Busca no servidor) por ser a abordagem que garante escalabilidade, embora o banco atual possua cerca de 2.000 operadoras, em um cenário com milhões de registros, utilizar a opção B causaria lentidão e consumo excessivo de memória no cliente, ao realizar a busca no servidor, garantimos que o usuário sempre filtre sobre a base de dados completa e atualizada, e não apenas sobre os dados que já foram carregados na página atual.

### Gerenciamento de estado:
Optei pela opção B (Pinia) pois ela permite centralizar a lógica de busca e as estatísticas, garantindo que o estado da paginação seja preservado mesmo ao navegar entre a lista e os detalhes da operadora.

### Performance da tabela:
Optei por renderização de tabela baseada em paginação simples, pois para o volume de dados atual, o custo de memória é baixo, se o volume aumentasse para milhões, a estratégia seria migrar para Virtual Scrolling.

### Tratamento de erros e loading:
Estados de Loading: implementei estados de carregamento reativos no Pinia para fornecer feedback visual imediato ao utilizador, evitando que este interaja com uma interface vazia enquanto os dados são processados.

Erros de API: no frontend, utilizo blocos try/catch para capturar falhas de rede, em caso de erro, a aplicação limpa o estado atual e exibe mensagens (ex: "Sem dados disponíveis"), em vez de apenas falhar silenciosamente no terminal.

Dados Vazios: implementei renderização condicional para tratar cenários onde uma operadora existe, mas não possui lançamentos financeiros, garantindo que o gráfico não tente processar dados nulos.

## Exemplos Postman:
Consulta: GET `http://127.0.0.1:8000/api/operadoras?page=1&limit=1`<br>
Resultado esperado: `{
    "data": [
        {
            "cnpj": "19541931000125",
            "registro_ans": "419761",
            "razao_social": "18 DE JULHO ADMINISTRADORA DE BENEFÍCIOS LTDA",
            "modalidade": "Administradora de Benefícios",
            "uf": "MG"
        }
    ],
    "total": 1110,
    "page": 1,
    "limit": 1,
    "total_pages": 1110
}`
<br>

Cosulta: GET `http://127.0.0.1:8000/api/operadoras/01685053000156`<br>
Resultado esperado: `{
    "cnpj": "01685053000156",
    "registro_ans": "006246",
    "razao_social": "SUL AMERICA COMPANHIA DE SEGURO SAÚDE",
    "modalidade": "Seguradora Especializada em Saúde",
    "uf": "RJ"
}`
<br>

Consulta: GET `http://127.0.0.1:8000/api/operadoras/01685053000156/despesas`<br>
Resultado esperado: `[
    {
        "data_referencia": "2025-01-01",
        "valor_despesas": "6360692010.44"
    },
    {
        "data_referencia": "2025-04-01",
        "valor_despesas": "6631142214.99"
    },
    {
        "data_referencia": "2025-07-01",
        "valor_despesas": "46289297.51"
    }
]`
<br>

Consulta: GET `http://127.0.0.1:8000/api/estatisticas`<br>
Resultado esperado `{
    "total_despesas": 129816513011.45,
    "media_geral": 60718668.38702058,
    "top_5_operadoras": [
        {
            "modalidade": "Seguradora Especializada em Saúde",
            "id": 1,
            "valor_total": 13038123522.94,
            "desvio_padrao": 3726148880.53,
            "registro_ans": "006246",
            "razao_social": "SUL AMERICA COMPANHIA DE SEGURO SAÚDE",
            "uf": "RJ",
            "media_trimestral": 4346041174.31
        },
        ...outras operadoras
    ],
    "distribuicao_uf": [
        {
            "uf": "SC",
            "total": 2245253868.27
        },
        ...outras UFs
    ]
}`




