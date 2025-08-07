from fastapi import FastAPI, Request
import uvicorn
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Webhook Receiver")

@app.post("/webhook")
async def webhook_receiver(request: Request):
    """Receive and log webhook events"""
    body = await request.json()
    logger.info(f"Received webhook event: {body}")
    return {"status": "success", "message": "Webhook received"}

if __name__ == "__main__":
    uvicorn.run("webhook_receiver:app", host="0.0.0.0", port=8002, reload=True)
