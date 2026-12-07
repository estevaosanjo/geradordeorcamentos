from flask import Blueprint, request
from decimal import Decimal, InvalidOperation

pdf_bp = Blueprint("pdf", __name__)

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
        "nome_cliente": request.form.get("nome_cliente"),
        "quantidade_orc": request.form.get("quantidade_orc"),
        "data_orc": request.form.get("data_orc")
    }

    servicos = request.form.getlist("servico")
    descricoes = request.form.getlist("descricao")
    quantidades = request.form.getlist("quantidade")
    valores_unitarios = request.form.getlist("valor_unitario")
   
    if not (
        len(servicos)
       == len(descricoes)
       == len(quantidades)
       == len(valores_unitarios)
    ):
     return "Os dados dos serviços estão incompletos", 400

    lista_servicos = []
    total_geral = Decimal("0.00")

    try:
     for nome, descricao, quantidade, valor in zip(
        servicos, descricoes, quantidades, valores_unitarios
        ):
        qtd = Decimal(quantidade)
        valor_unitario = Decimal(valor)

        if not qtd.is_finite() or not valor_unitario.is_finite():
            return "Quantidade ou valor inválido", 400

        if qtd <= 0 or valor_unitario < 0:
            return "Quantidade ou valor inválido", 400

        total = qtd * valor_unitario

        lista_servicos.append({
            "nome": nome,
            "descricao": descricao,
            "quantidade": qtd,
            "valor_unitario": valor_unitario,
            "total": total
        })

        total_geral += total

    except (InvalidOperation, ValueError):
         return "Erro ao converter os valores dos serviços", 400



    print(empresa)
    print(cliente)
    print("Serviços:", servicos)
    print("Descrições:", descricoes)
    print("Quantidades:", quantidades)
    print("Valores unitários:", valores_unitarios)
    print("Serviços organizados:", lista_servicos)
    print("Total geral:", total_geral)

    return "Dados recebidos"