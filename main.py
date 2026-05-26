import os
import logging
from fastapi import FastAPI, BackgroundTasks, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import httpx

import database

# Configure environment and logging
load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("AsyncWebhookHub")

app = FastAPI(
    title="Async Webhook Hub & Event Relay",
    description="Asynchronous microservice managing and dispatching webhook events.",
    version="1.0.0"
)

# Initialize SQLite database tables on startup
@app.on_event("startup")
def startup_event():
    database.init_db()

# Input Validation Schema
class WebhookPayload(BaseModel):
    event_type: str
    source: str
    data: dict

# Simulated Alert Dispatcher (Background Task)
async def dispatch_webhook_alert_task(event_id: int, event_type: str, source: str, data: dict):
    """Asynchronous background worker dispatches a styled payload relay to slack/telegram."""
    logger.info(f"[Worker] Starting asynchronous dispatch for Event ID: {event_id}")
    
    # Check if a live discord/telegram webhook exists in variables
    target_webhook_url = os.getenv("DISPATCH_WEBHOOK_URL", "")
    
    message = f"🚨 **[Webhook Alert]** New Event Detected!\n• **ID**: {event_id}\n• **Source**: {source}\n• **Type**: {event_type}\n• **Summary**: {data.get('summary', 'No summary details provided')}"
    
    if target_webhook_url.strip():
        try:
            async with httpx.AsyncClient() as client:
                # Dispatch alert dynamically to the target endpoint
                response = await client.post(target_webhook_url, json={"content": message}, timeout=5.0)
                if response.status_code in [200, 204]:
                    logger.info("[Worker] Successfully dispatched alert webhook payload.")
                else:
                    logger.warning(f"[Worker] Webhook dispatch responded with status code: {response.status_code}")
        except Exception as e:
            logger.error(f"[Worker] Critical error dispatching webhook HTTP alert: {str(e)}")
    else:
        # Beautiful stdout simulation logging if no active webhook URL is loaded
        logger.info("[Worker] Simulated Webhook Relay Alert triggered successfully!")
        logger.info(f"\n=================== SIMULATED OUTBOX DISPATCH ===================\n{message}\n================================================================")

@app.post("/api/webhook")
async def receive_webhook(payload: WebhookPayload, background_tasks: BackgroundTasks):
    """Endpoint logs incoming webhooks and queues background dispatch tasks."""
    try:
        logger.info(f"Received API webhook. Source: '{payload.source}' | Event: '{payload.event_type}'")
        
        # 1. Log event immediately in the database
        event_id = database.log_event(
            event_type=payload.event_type,
            source=payload.source,
            payload=payload.data
        )
        
        # 2. Queue asynchronous alert relay task in the background
        background_tasks.add_task(
            dispatch_webhook_alert_task,
            event_id=event_id,
            event_type=payload.event_type,
            source=payload.source,
            data=payload.data
        )
        
        return JSONResponse(
            status_code=202,
            content={
                "status": "accepted",
                "message": "Webhook payload registered. Dispatch queued in background worker.",
                "event_id": event_id
            }
        )
    except Exception as e:
        logger.error(f"Error processing incoming webhook API call: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error parsing webhook.")

@app.get("/api/events")
def list_events(limit: int = Query(10, ge=1, le=100)):
    """Retrieves the latest registered webhook event payloads from the database."""
    return database.get_recent_events(limit)

@app.get("/", response_class=HTMLResponse)
def index_status():
    """Simple status interface dashboard explaining endpoints to recruiters."""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Async Webhook Hub Status</title>
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #0F172A; color: #E2E8F0; margin: 40px; }
            h1 { color: #38BDF8; border-bottom: 2px solid #1E293B; padding-bottom: 10px; }
            .card { background: #1E293B; border-radius: 8px; padding: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 20px; }
            code { background: #0F172A; color: #38BDF8; padding: 3px 6px; border-radius: 4px; font-family: monospace; }
            .btn { display: inline-block; background: #0284C7; color: white; padding: 8px 16px; border-radius: 4px; text-decoration: none; font-weight: bold; margin-top: 10px; }
            .btn:hover { background: #0369A1; }
        </style>
    </head>
    <body>
        <h1>📡 Async Webhook Hub & Event Relay</h1>
        <div class="card">
            <h2>System Status: <span style="color:#10B981;">ONLINE</span></h2>
            <p>This microservice is up and processing asynchronous event tasks.</p>
        </div>
        <div class="card">
            <h3>API Documentation</h3>
            <ul>
                <li><strong>POST</strong> <code>/api/webhook</code> - Send payload to queue async workers.</li>
                <li><strong>GET</strong> <code>/api/events</code> - Inspect logged payloads.</li>
            </ul>
            <a href="/docs" class="btn" target="_blank">Open Swagger UI API Docs</a>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=200)
