# 📡 Async Webhook Hub & Event Relay

An asynchronous microservice designed in Python to handle webhook events and coordinate background relays. This FastAPI backend receives structured webhook payloads, logs them immediately to an SQLite database, returns an instant confirmation status (`202 Accepted`) to bypass API time-outs, and launches a background task worker to route alerts dynamically to communications channels.

---

## 🛠️ Tech Stack & Key Features

*   **REST API Layer**: Built on **FastAPI** with structural **Pydantic** schema input validations.
*   **Asynchronous Processing**: Uses Python's native `asyncio` and FastAPI's `BackgroundTasks` to process relays without blocking client-facing responses.
*   **Structured Storage**: Robust **SQLite** event ledger database logger tracking timestamps and processed tags.
*   **Dynamic Relays**: Utilizes **HTTPX AsyncClient** to forward payload summaries securely.
*   **Interactive Swagger Docs**: Built-in developer dashboard accessible directly at `/docs` or `/redoc`.

---

## 📐 Architecture Workflow

```mermaid
graph TD
    Client["Client / Third-Party Webhook App"] -->|1. POST Request /api/webhook| API["FastAPI API Server"]
    API -->|2. Fast Database Log| DB[("SQLite Database webhooks.db")]
    API -->|3. Accept Trigger| Confirm["202 Accepted Response (Instant)"]
    API -->|4. Queue Task| Worker["Background Worker process"]
    Worker -->|5. HTTP Relay Request| Relay["Communications Relay Endpoint (Slack/Discord)"]
```

---

## 🚀 How to Install and Run

### 1. Configure the Environment
Open a terminal in this directory and create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Set Up Credentials (Optional)
Create a `.env` file in the root folder:
```env
DISPATCH_WEBHOOK_URL=your_discord_or_slack_webhook_url_here
```
*(If no active Dispatch URL is provided, the backend successfully runs a mock stdout dispatch block simulator, letting you inspect payloads in the terminal log immediately).*

### 3. Launch the Server
```bash
uvicorn main:app --host 127.0.0.1 --port 9000 --reload
```
Open your browser and navigate to **[http://localhost:9000](http://localhost:9000)**.

---

## 🧪 Testing with cURL

You can test the asynchronous webhook receiver using a simple cURL command in a separate terminal:

```bash
curl -X POST "http://127.0.0.1:9000/api/webhook" \
     -H "Content-Type: application/json" \
     -d '{
       "event_type": "transaction.completed",
       "source": "Stripe Gateway",
       "data": {
         "amount": 250.00,
         "currency": "USD",
         "summary": "Successful contract deposit payment for Python Backend Services."
       }
     }'
```

To review all logged webhook entries:
```bash
curl "http://127.0.0.1:9000/api/events"
```

---

## 👤 Developer Profile
Created as part of a Python Automation portfolio for independent remote contracts.
👉 *LinkedIn: [Facundo Pavon](https://linkedin.com)*
👉 *GitHub: [@fpavon2005](https://github.com/fpavon2005)*
