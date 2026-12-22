import ai
import analysis
import send_mail


def main():
    # Orquestra a exportação da análise exploratória, geração do relatório com IA e envio por e-mail.
    analysis.export_analysis_json(analysis.df)
    ai.generate_ai_report()
    send_mail.send_email()


if __name__ == "__main__":
    main()
