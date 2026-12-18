from flask import Blueprint, request, render_template, send_file
from weasyprint import HTML
from io import BytesIO
import re
from decimal import Decimal, InvalidOperation

pdf_bp = Blueprint("pdf", __name__)

def formatar_real(valor):
    numero = f"{valor:,.2f}"
    return numero.replace(",", "_").replace(".", ",").replace("_", ".")

@pdf_bp.route("/gerar-pdf", methods=["POST"])
def gerarorcamento():
    empresa = {
        "empresa": request.form.get("nome_empresa"),
        "cnpj": request.form.get("cnpj"),
        "website": request.form.get("website"),
        "whatsapp": request.form.get("whatsapp"),
        "instagram": request.form.get("instagram"),
        "email": request.form.get("email")
    }

    cliente = {
        "nome": request.form.get("nome_cliente"),
        "quantidade_orc": request.form.get("quantidade_orc"),
        "data_orc": request.form.get("data_orc")
    }

    dados_servicos = {}

    for chave, valor in request.form.items(multi=True):
        if not chave.startswith("servicos["):
            continue

        resultado = re.fullmatch(
            r"servicos\[(0|[1-9]\d*)\]\[(nome|descricao|quantidade|valor_unitario)\]",
            chave
        )

        if resultado is None:
            return "Identificador de serviço inválido", 400

        id_servico = int(resultado.group(1))
        campo = resultado.group(2)

        if id_servico not in dados_servicos:
            dados_servicos[id_servico] = {}

        if campo in dados_servicos[id_servico]:
            return "Campo duplicado no serviço", 400

        dados_servicos[id_servico][campo] = valor.strip()

    if not dados_servicos:
        return "Adicione pelo menos um serviço", 400

    lista_servicos = []
    total_geral = Decimal("0.00")

    campos_necessarios = {
        "nome",
        "descricao",
        "quantidade",
        "valor_unitario"
    }

    for id_servico, dados in sorted(dados_servicos.items()):
        if set(dados) != campos_necessarios:
            return f"Dados incompletos no serviço {id_servico}", 400

        if not dados["nome"]:
            return f"Nome não informado no serviço {id_servico}", 400

        try:
            qtd = Decimal(dados["quantidade"])
            valor_unitario = Decimal(dados["valor_unitario"])

            if not qtd.is_finite() or not valor_unitario.is_finite():
                return "Quantidade ou valor inválido", 400

            if qtd <= 0 or qtd != qtd.to_integral_value():
                return "A quantidade deve ser um inteiro positivo", 400

            if valor_unitario < 0:
                return "O valor unitário não pode ser negativo", 400

            if valor_unitario != valor_unitario.quantize(Decimal("0.01")):
                return "O valor unitário deve ter no máximo duas casas decimais", 400

            total = qtd * valor_unitario

        except (InvalidOperation, ValueError):
            return f"Erro nos valores do serviço {id_servico}", 400

        lista_servicos.append({
            "id": id_servico,
            "nome": dados["nome"],
            "descricao": dados["descricao"],
            "quantidade": qtd,
            "valor_unitario": valor_unitario,
            "total": total
        })

        total_geral += total

    informacoes = {
       "pagamento": request.form.get("forma_pagamento"),
       "prazo": request.form.get("prazo_conclusao"),
       "validade": request.form.get("validade"),
       "observacoes": request.form.get("observacoes")
    }

    logo = request.files.get("logo")



    print(empresa)
    print(cliente)
    print("Serviços organizados:", lista_servicos)
    print("Total geral:", total_geral)

    html = render_template(
        "orcamentopdf.html",
        empresa=empresa,
        cliente=cliente,
        lista_servicos=lista_servicos,
        total_geral=total_geral,
        informacoes=informacoes,
        logo_url=None
    )

    pdf = HTML(
        string=html,
        base_url=request.url_root
    ).write_pdf()

    return send_file(
        BytesIO(pdf),
        mimetype="application/pdf",
        as_attachment=True,
        download_name="orcamento.pdf"
    )