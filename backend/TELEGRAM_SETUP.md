# Telegram Bot Integration Setup

## Configuration

Set the following environment variables in `.env`:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
TELEGRAM_WEBHOOK_SECRET=your_webhook_secret_for_signing
```

## Getting a Bot Token

1. Talk to [@BotFather](https://t.me/botfather) on Telegram
2. Use `/newbot` command
3. Follow the prompts to create a new bot
4. Copy the bot token provided

## Webhook Setup

The application provides a webhook endpoint at:
```
POST /api/v1/telegram/webhook
```

Register your webhook with Telegram:
```bash
curl -X POST "https://api.telegram.org/bot<YOUR_TOKEN>/setWebhook" \
  -d "url=https://yourdomain.com/api/v1/telegram/webhook"
```

## Request Signing

All webhook requests include an `X-Signature` header with HMAC-SHA256 signature:

```
X-Signature: <hex-encoded-sha256-hmac>
```

The signature is computed as:
```
HMAC-SHA256(webhook_secret, request_body)
```

## Medication Reminder Flow

1. **Scheduler triggers** every minute to check for pending medications
2. **Medication reminders sent** with inline buttons:
   - ✅ "Taken" - Marks medication as taken
   - ⏭️ "Snooze 30" - Delays reminder by 30 minutes
   - ❌ "Skip" - Marks medication as skipped
3. **Callbacks processed** via webhook
4. **Medication log updated** with status and timestamp
5. **Failed notifications** recorded in dead-letter queue for retry

## Telegram Message Format

Messages are sent in HTML format with structured layout:

```
⏰ เตือนเวลากินยา

💊 ยา: [Medication Name]
💉 ปริมาณ: [Dose]
📋 วิธีใช้: [Administration Method]
⚠️ เมื่อ: [PRN Condition] (if applicable)

กรุณากดปุ่มเมื่อกินยาแล้ว
```

## Circuit Breaker

The Telegram service includes a circuit breaker with:
- **Failure threshold**: 5 consecutive failures
- **Recovery timeout**: 300 seconds
- **Auto-recovery**: Attempts recovery after timeout

When circuit opens, API calls are rejected to prevent cascading failures.

## Retry Policy

Failed requests are retried with exponential backoff:
- **Max attempts**: 3
- **Initial delay**: 2 seconds
- **Max delay**: 10 seconds
- **Multiplier**: 1

## Error Handling

Failed notifications are recorded in `failed_notifications` table:
- `medication_log_id`: Reference to medication log
- `status`: "failed" or other status
- `error_message`: Error details
- `retry_count`: Number of retry attempts
- `last_retry_at`: Timestamp of last retry attempt

Failed notifications can be retried later by processing the DLQ.

## Testing with ngrok

For local development, use ngrok to expose your local server:

```bash
ngrok http 8000
```

Then register the ngrok URL as webhook:
```bash
curl -X POST "https://api.telegram.org/bot<TOKEN>/setWebhook" \
  -d "url=https://your-ngrok-url.ngrok.io/api/v1/telegram/webhook"
```

## Monitoring

Monitor these metrics:
- `telegram_api_requests_total` - Total API requests
- `telegram_api_requests_failed` - Failed requests
- `medication_notifications_total` - Notifications sent
- `notification_latency_seconds` - Time from scheduled to sent

## Notes

- Messages are rate-limited by Telegram (1 message per second per chat)
- Message IDs for editing are stored in failed_notifications
- Webhooks must respond within 30 seconds
- Maximum message length: 4096 characters
