from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from aws_alerts.send_alert import send_sns_alert

router = APIRouter()

class AlertRequest(BaseModel):
    message: str
    topic_arn: str = None
    subject: str = "FarmTech API Alert"

@router.post("/disparar", summary="Dispara um alerta AWS SNS")
def disparar_alerta(alert: AlertRequest):
    """
    Recebe uma mensagem e dispara um alerta via AWS SNS.
    Se as credenciais não estiverem configuradas, retorna um Mock.
    """
    try:
        response = send_sns_alert(alert.message, alert.topic_arn, alert.subject)
        return {"status": "sucesso", "aws_response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
