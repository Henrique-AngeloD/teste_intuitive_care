DROP TABLE IF EXISTS despesas_agregadas;
DROP TABLE IF EXISTS consolidado_despesas;
DROP TABLE IF EXISTS operadoras;

CREATE TABLE operadoras (
    cnpj VARCHAR(14) PRIMARY KEY,
    registro_ans VARCHAR(20),
    razao_social VARCHAR(255) NOT NULL,
    modalidade VARCHAR(100),
    uf CHAR(2)
);

CREATE TABLE consolidado_despesas (
    id SERIAL PRIMARY KEY,
    cnpj VARCHAR(14),
    data_referencia DATE NOT NULL,
    valor_despesas DECIMAL(18,2) NOT NULL
);

CREATE TABLE despesas_agregadas (
    id SERIAL PRIMARY KEY,
    razao_social VARCHAR(255),
    uf CHAR(2),
    modalidade VARCHAR(100),
    registro_ans VARCHAR(20),
    valor_total DECIMAL(18,2),
    media_trimestral DECIMAL(18,2),
    desvio_padrao DECIMAL(18,2)
);

CREATE INDEX idx_data_despesa ON consolidado_despesas(data_referencia);
CREATE INDEX idx_cnpj_despesa ON consolidado_despesas(cnpj);
CREATE INDEX idx_agregado_uf ON despesas_agregadas(uf);
CREATE INDEX idx_agregado_valor ON despesas_agregadas(valor_total DESC);