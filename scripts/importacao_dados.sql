\copy operadoras(cnpj, registro_ans, razao_social, modalidade, uf) FROM 'C:/Users/henri/Documents/Desafio Intuitive Care/data/processed/operadoras_limpas.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',', ENCODING 'UTF8');
-- Utilizei \copy ao invés de COPY para contornar questões de permissão no meu sistema

\copy despesas_agregadas(razao_social, uf, modalidade, registro_ans, valor_total, media_trimestral, desvio_padrao) FROM 'C:/Users/henri/Documents/Desafio Intuitive Care/data/processed/despesas_agregadas.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',', ENCODING 'UTF8');

CREATE TABLE stg_consolidado (
    cnpj VARCHAR(14), 
    razao VARCHAR(255), 
    trimestre INT, 
    ano INT, 
    valor DECIMAL(18,2)
);

\copy stg_consolidado FROM 'C:/Users/henri/Documents/Desafio Intuitive Care/data/processed/consolidado_despesas.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',', ENCODING 'UTF8');

INSERT INTO consolidado_despesas (cnpj, data_referencia, valor_despesas)
SELECT 
    cnpj,
    CAST(ano || '-' || ((trimestre - 1) * 3 + 1) || '-01' AS DATE),
    valor
FROM stg_consolidado;

DROP TABLE stg_consolidado;