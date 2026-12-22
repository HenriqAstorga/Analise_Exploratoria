import os
import re
import smtplib
from datetime import datetime
from html import escape
from pathlib import Path

from dotenv import dotenv_values
from redmail import gmail


# Define o diretório raiz do módulo para localizar .env e relatorio.txt independente de onde o script for executado
PROJECT_DIR = Path(__file__).resolve().parent
DOCS_DIR = PROJECT_DIR / "docs"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _configure_gmail() -> None:
    #Carrega as credenciais do .env e configura o servidor SMTP SSL do Gmail

    # Carrega o .env sob demanda para não quebrar o projeto apenas ao importar este módulo
    config = dotenv_values(PROJECT_DIR / ".env")

    gmail.username = (
        config.get("GMAIL_USERNAME") or os.getenv("GMAIL_USERNAME") or ""
    ).strip()
    app_password = (
        config.get("GMAIL_APP_PASSWORD")
        or config.get("GMAIL_PASSWORD")
        or os.getenv("GMAIL_APP_PASSWORD")
        or os.getenv("GMAIL_PASSWORD")
    )
    # Remove espaços caso a senha de app tenha sido colada com separadores (ex: "xxxx xxxx xxxx xxxx"), que é a padrão quando você cria
    gmail.password = "".join(app_password.split()) if app_password else None

    if not gmail.username or not gmail.password:
        raise RuntimeError(
            "Configure GMAIL_USERNAME e GMAIL_APP_PASSWORD (ou GMAIL_PASSWORD) "
            "no arquivo .env do projeto."
        )

    gmail.host = "smtp.gmail.com"
    gmail.port = 465
    gmail.cls_smtp = smtplib.SMTP_SSL
    gmail.use_starttls = False


def greeting() -> str:
    #Retorna a saudação adequada de acordo com o horário atual.
    current_hour = datetime.now().hour
    if 5 <= current_hour < 12:
        return "Bom dia"
    if 12 <= current_hour < 18:
        return "Boa tarde"
    return "Boa noite"


def send_email(
    recipient: str | None = None,
    report_path: str | Path | None = None,
) -> bool:
    #Lê o relatorio.txt gerado pela IA e envia por e-mail em formato texto e HTML.
    _configure_gmail()

    # Usa a pasta src/docs como padrão para alinhar com o local onde ai.py salva o relatorio.txt
    path = Path(report_path) if report_path else (DOCS_DIR / "relatorio.txt")
    if not path.is_file():
        raise FileNotFoundError(
            f"Relatório não encontrado: {path}. "
            "Gere o relatório antes de enviar o e-mail."
        )

    report = path.read_text(encoding="utf-8").strip()  # Carrega o relatório gerado por IA
    
    target_email = (
        recipient.strip()
        if recipient
        else input("Digite o e-mail do destinatário: ").strip()
    )

    while not EMAIL_PATTERN.match(target_email):
        target_email = input(
            "E-mail inválido, digite o e-mail do destinatário novamente: "
        ).strip()

    hello = greeting()
    text_body = (
        f"{hello},\n\n"
        "Segue o relatório da análise exploratória:\n\n"
        f"{report}\n"
    )

    # Escapa caracteres especiais do relatório para renderizar com segurança dentro do HTML
    html_body = f"""\
<html>
  <body style="font-family: Arial, sans-serif; color: #222; line-height: 1.5;">
    <p>{hello},</p>
    <p>Segue o relatório da análise exploratória:</p>
    <pre style="font-family: Consolas, 'Courier New', monospace; white-space: pre-wrap; overflow-wrap: break-word; background-color: #f5f5f5; padding: 16px; border-radius: 6px;">{escape(report)}</pre>
  </body>
</html>
"""

    try:
        gmail.send(
            subject="Relatório de Análise Exploratória",
            receivers=[target_email],
            text=text_body,
            html=html_body,
        )
    except smtplib.SMTPAuthenticationError as err:
        # Lança RuntimeError em vez de SystemExit para permitir tratamento pelo main.py ou interface
        raise RuntimeError(
            "Falha de autenticação do Gmail. Confirme GMAIL_USERNAME e GMAIL_APP_PASSWORD no .env."
        ) from err
    except smtplib.SMTPServerDisconnected as err:
        raise RuntimeError(
            "O Gmail encerrou a conexão durante a autenticação. Gere uma nova senha de app no Google."
        ) from err

    print(f"E-mail enviado com sucesso para: {target_email}")
    return True



