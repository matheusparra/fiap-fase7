import boto3
import os
from botocore.exceptions import NoCredentialsError, ClientError

def send_sns_alert(message, topic_arn=None, subject="FarmTech Alert"):
    """
    Envia um alerta via AWS SNS.
    
    Args:
        message (str): O corpo da mensagem.
        topic_arn (str): O ARN do tópico SNS. Se None, tenta pegar da env var AWS_SNS_TOPIC_ARN.
        subject (str): Assunto do e-mail (se o protocolo for email).
        
    Returns:
        str: Message ID se sucesso, ou mensagem de erro/mock.
    """
    
    # Tenta pegar ARN do ambiente se não fornecido
    if not topic_arn:
        topic_arn = os.getenv("AWS_SNS_TOPIC_ARN")
        
    # Verifica credenciais (simples check se as vars existem)
    aws_key = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret = os.getenv("AWS_SECRET_ACCESS_KEY")
    
    if not aws_key or not aws_secret or not topic_arn:
        print("[MOCK] Credenciais AWS ou Tópico ARN não configurados. Alerta simulado.")
        print(f"[MOCK] Enviando para {topic_arn}: {subject} - {message}")
        return f"Mock Alert Sent: {message[:20]}..."

    try:
        sns_client = boto3.client(
            "sns",
            aws_access_key_id=aws_key,
            aws_secret_access_key=aws_secret,
            region_name=os.getenv("AWS_REGION", "us-east-1")
        )
        
        response = sns_client.publish(
            TopicArn=topic_arn,
            Message=message,
            Subject=subject
        )
        
        return response['MessageId']
        
    except NoCredentialsError:
        return "Erro: Credenciais AWS não encontradas."
    except ClientError as e:
        return f"Erro AWS: {e}"
    except Exception as e:
        return f"Erro desconhecido: {e}"

if __name__ == "__main__":
    # Teste local
    print(send_sns_alert("Teste de alerta via terminal", subject="Teste Local"))