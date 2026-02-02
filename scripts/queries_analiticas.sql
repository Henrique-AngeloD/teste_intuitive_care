-- Query 1: Top 5 operadoras com maior crescimento percentual
WITH tri_limites AS (
    SELECT MIN(data_referencia) as inicio, MAX(data_referencia) as fim FROM consolidado_despesas
),
resumo_valores AS (
    SELECT 
        cnpj,
        SUM(CASE WHEN data_referencia = (SELECT inicio FROM tri_limites) THEN ABS(valor_despesas) ELSE 0 END) as v_inicial,
        SUM(CASE WHEN data_referencia = (SELECT fim FROM tri_limites) THEN ABS(valor_despesas) ELSE 0 END) as v_final
    FROM consolidado_despesas GROUP BY cnpj
)
SELECT 
    o.razao_social, 
    ROUND(((v_final - v_inicial) / NULLIF(v_inicial, 0)) * 100, 2) as crescimento_pct
FROM resumo_valores v
JOIN operadoras o ON v.cnpj = o.cnpj
WHERE v_inicial > 0 
ORDER BY crescimento_pct DESC LIMIT 5;

-- Query 2: Distribuição de despesas por UF (Total e Média por Operadora)
SELECT 
    o.uf,
    SUM(d.valor_despesas) as despesa_total,
    ROUND(SUM(d.valor_despesas) / COUNT(DISTINCT d.cnpj), 2) as media_por_operadora
FROM consolidado_despesas d
JOIN operadoras o ON d.cnpj = o.cnpj
GROUP BY o.uf
ORDER BY despesa_total DESC LIMIT 5;

-- Query 3: Operadoras acima da média em pelo menos 2 de 3 trimestres
WITH media_por_trimestre AS (
    SELECT data_referencia, AVG(valor_despesas) as media_valor 
    FROM consolidado_despesas GROUP BY data_referencia
),
ranking AS (
    SELECT 
        d.cnpj,
        COUNT(*) as frequencia_acima
    FROM consolidado_despesas d
    JOIN media_por_trimestre m ON d.data_referencia = m.data_referencia
    WHERE d.valor_despesas > m.media_valor
    GROUP BY d.cnpj
)
SELECT COUNT(*) as qtd_operadoras_acima_da_media
FROM ranking 
WHERE frequencia_acima >= 2;