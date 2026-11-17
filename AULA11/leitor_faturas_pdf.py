from pathlib import Path
import re
import pandas as pd
import pdfplumber

PASTA_ATUAL = Path(__file__).resolve().parent
ARQUIVO_EXCEL = PASTA_ATUAL / "relatorio_faturas.xlsx"


def extrair_texto_pdf(caminho_pdf: Path) -> str:
    paginas_texto = []
    with pdfplumber.open(caminho_pdf) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text()
            if texto:
                paginas_texto.append(texto)
    return "\n".join(paginas_texto)


def extrair_dados_fatura(texto: str, nome_arquivo: str) -> dict[str, str]:
    match_documento = re.search(
        r"\b(?:\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}|\d{9})\b", texto
    )
    nif_cnpj = match_documento.group(0) if match_documento else "Não encontrado"

    match_valor = re.search(
        r"(?:VALOR\s+TOTAL|Total(?:\s+a\s+pagar)?)\s*:\s*(R\$\s*\d{1,3}(?:\.\d{3})*,\d{2}|\d+(?:[.,]\d{2})?)",
        texto,
        re.IGNORECASE,
    )
    valor_total = match_valor.group(1).strip() if match_valor else "Não encontrado"

    return {
        "arquivo": nome_arquivo,
        "nif_cnpj": nif_cnpj,
        "valor_total": valor_total,
    }


def processar_faturas(pasta: Path) -> list[dict[str, str]]:
    resultados = []
    arquivos_pdf = sorted(pasta.rglob("*.pdf"))

    for arquivo_pdf in arquivos_pdf:
        texto_completo = extrair_texto_pdf(arquivo_pdf)
        dados = extrair_dados_fatura(texto_completo, arquivo_pdf.name)
        resultados.append(dados)

    return resultados


def main() -> None:
    registros = processar_faturas(PASTA_ATUAL)
    df = pd.DataFrame(registros)

    print("Dados extraídos das faturas:\n")
    print(df.to_string(index=False))

    df.to_excel(ARQUIVO_EXCEL, index=False)
    print(f"\nRelatório salvo com sucesso em: {ARQUIVO_EXCEL.name}")


if __name__ == "__main__":
    main()