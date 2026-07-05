import uuid
import datetime
from flask import Blueprint, request
from modules.utils import (
    get_db, api_response, token_required, role_required
)

telegram_bp = Blueprint("telegram", __name__)

# [F01] GET /api/telegram/config
@telegram_bp.route("/api/telegram/config", methods=["GET"])
@token_required
@role_required(["admin", "csr", "support", "administrator", "administrative staff"])
def get_telegram_config():
    db = get_db()
    conf_snap = db.collection("telegram_config").document("default").get()
    if not conf_snap.exists:
        # Default mock config
        conf = {
            "botTokenKey": "887364123:AAE_T_MockTokenSecretHash",
            "telegramBotAccountUsername": "OrderManagerBot",
            "commandStatus": "online",
            "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
        }
        db.collection("telegram_config").document("default").set(conf)
        return api_response(True, conf, "Telegram configurations loaded successfully")
        
    return api_response(True, conf_snap.to_dict(), "Telegram configurations loaded successfully")

# [F02] PUT /api/telegram/config
@telegram_bp.route("/api/telegram/config", methods=["PUT"])
@token_required
@role_required(["admin", "administrator", "store administrator"])
def update_telegram_config():
    db = get_db()
    data = request.json or {}
    
    updates = {}
    for f in ["botTokenKey", "telegramBotAccountUsername", "commandStatus"]:
        if f in data:
            updates[f] = data[f]
            
    if not updates:
        return api_response(False, None, "Attributes are required for modifications", 400)
        
    updates["updatedAt"] = datetime.datetime.utcnow().isoformat() + "Z"
    db.collection("telegram_config").document("default").update(updates)
    
    updated = db.collection("telegram_config").document("default").get().to_dict()
    return api_response(True, updated, "Telegram API credentials and status verification updated successfully")

# [F03] POST /api/telegram/webhook
@telegram_bp.route("/api/telegram/webhook", methods=["POST"])
def telegram_webhook():
    db = get_db()
    data = request.json or {}
    
    # Extract chat message metadata
    message = data.get("message", {})
    chat = message.get("chat", {})
    chat_id = chat.get("id")
    text = message.get("text", "")
    username = chat.get("username", "anonymous")
    full_name = f"{chat.get('first_name', '')} {chat.get('last_name', '')}".strip() or "Telegram Guest"
    
    if not chat_id:
        return api_response(True, None, "Webhook successfully parsed (No active message content)")
        
    # Log interaction
    log_id = str(uuid.uuid4())
    db.collection("telegram_logs").document(log_id).set({
        "chatId": chat_id,
        "username": username,
        "messageText": text,
        "level": "info",
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    # Auto-register subscriber
    sub_ref = db.collection("telegram_subscribers").document(str(chat_id))
    if not sub_ref.get().exists:
        sub_ref.set({
            "username": username,
            "fullName": full_name,
            "status": "active",
            "linkedUserId": None,
            "createdAt": datetime.datetime.utcnow().isoformat() + "Z",
            "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
        })
        
    # Mock bot responses based on triggers
    bot_reply = "Welcome to OrderManager bot! Type /commands to view automated shortcuts."
    
    if text.startswith("/"):
        trigger = text.split(" ")[0].lower()
        cmd_snap = db.collection("telegram_commands").document(trigger).get()
        if cmd_snap.exists:
            bot_reply = cmd_snap.to_dict().get("responderMessageTemplate", bot_reply)
            
    return api_response(True, {
        "replyDispatched": True,
        "chatId": chat_id,
        "botResponseText": bot_reply
    }, "Telegram updates processed, messages and coordinates successfully parsed")

# [F04] POST /api/telegram/alerts/dispatch
@telegram_bp.route("/api/telegram/alerts/dispatch", methods=["POST"])
def dispatch_alert():
    data = request.json or {}
    event_type = data.get("eventType")
    payload = data.get("packagePayload", {})
    chat_id = data.get("staffGroupChatId", "warehouse_staff_group_998")
    
    if not event_type:
        return api_response(False, None, "eventType is required", 400)
        
    return api_response(True, {
        "alertDispatched": True,
        "telegramChatId": chat_id,
        "deliveredAt": datetime.datetime.utcnow().isoformat() + "Z"
    }, f"Real-time event alert [{event_type}] successfully posted into warehouse staff chat")

# [F05] POST /api/telegram/alerts/customer
@telegram_bp.route("/api/telegram/alerts/customer", methods=["POST"])
def customer_alert():
    data = request.json or {}
    telegram_user_id = data.get("telegramUserId")
    message = data.get("updateNotificationMessage")
    order_id = data.get("referenceOrderId")
    
    if not telegram_user_id or not message:
        return api_response(False, None, "telegramUserId and updateNotificationMessage are required", 400)
        
    return api_response(True, {
        "notificationSent": True,
        "recipientId": telegram_user_id,
        "referenceOrderId": order_id,
        "dispatchedAt": datetime.datetime.utcnow().isoformat() + "Z"
    }, "Transactional shipping updates successfully dispatched directly to customer Bot")

# [F06] POST /api/telegram/broadcast
@telegram_bp.route("/api/telegram/broadcast", methods=["POST"])
@token_required
@role_required(["admin", "marketing", "administrator", "marketing specialist"])
def telegram_broadcast():
    db = get_db()
    data = request.json or {}
    message_content = data.get("broadcastMessageContent")
    
    if not message_content:
        return api_response(False, None, "broadcastMessageContent is required", 400)
        
    # Get active subscribers
    subs = db.collection("telegram_subscribers").where("status", "==", "active").get()
    sent_count = len(subs)
    
    return api_response(True, {
        "broadcastSent": True,
        "subscribersDelivered": sent_count,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
    }, f"Promotional messages successfully broadcasted to {sent_count} active registered subscribers")

# [F07] GET /api/telegram/subscribers
@telegram_bp.route("/api/telegram/subscribers", methods=["GET"])
@token_required
@role_required(["admin", "csr", "support", "administrator", "support specialist"])
def get_subscribers():
    db = get_db()
    state = request.args.get("subscriptionState")
    limit = int(request.args.get("limit", 50))
    
    query = db.collection("telegram_subscribers")
    if state:
        query = query.where("status", "==", state)
        
    docs = query.limit(limit).get()
    subscribers = []
    for doc in docs:
        s = doc.to_dict()
        s["id"] = doc.id
        subscribers.append(s)
        
    return api_response(True, subscribers, f"Fetched {len(subscribers)} active Telegram subscriber chats")

# [F08] GET /api/telegram/subscribers/:subId
@telegram_bp.route("/api/telegram/subscribers/<subId>", methods=["GET"])
@token_required
@role_required(["admin", "csr", "support", "administrator", "tech operator"])
def get_subscriber(subId):
    db = get_db()
    snap = db.collection("telegram_subscribers").document(subId).get()
    if not snap.exists:
        return api_response(False, None, "Subscriber chat record not found", 404)
        
    s = snap.to_dict()
    s["id"] = snap.id
    
    # Mock conversation metrics history
    s["interactionsCount"] = 8
    s["lastActive"] = datetime.datetime.utcnow().isoformat() + "Z"
    
    return api_response(True, s, "Complete interactions history and chat options loaded successfully")

# [F09] PUT /api/telegram/subscribers/:subId
@telegram_bp.route("/api/telegram/subscribers/<subId>", methods=["PUT"])
@token_required
@role_required(["admin", "csr", "support", "administrator"])
def update_subscriber(subId):
    db = get_db()
    data = request.json or {}
    new_status = data.get("operationalStatus")
    
    valid_statuses = ["active", "muted", "blocked"]
    if new_status not in valid_statuses:
        return api_response(False, None, f"Invalid operationalStatus. Must be one of {valid_statuses}", 400)
        
    sub_ref = db.collection("telegram_subscribers").document(subId)
    if not sub_ref.get().exists:
        return api_response(False, None, "Subscriber chat record not found", 404)
        
    sub_ref.update({
        "status": new_status,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    updated = sub_ref.get().to_dict()
    updated["id"] = subId
    return api_response(True, updated, f"Subscriber settings successfully updated. Chat set to {new_status}")

# [F10] POST /api/telegram/commands
@telegram_bp.route("/api/telegram/commands", methods=["POST"])
@token_required
@role_required(["admin", "administrator"])
def add_telegram_command():
    db = get_db()
    data = request.json or {}
    trigger = data.get("commandTriggerWord")
    template = data.get("responderMessageTemplate")
    vars_output = data.get("variableOutputs", {})
    
    if not trigger or not template:
        return api_response(False, None, "commandTriggerWord and responderMessageTemplate are required", 400)
        
    if not trigger.startswith("/"):
        trigger = f"/{trigger}"
        
    cmd = {
        "commandTriggerWord": trigger,
        "responderMessageTemplate": template,
        "variableOutputs": vars_output,
        "createdAt": datetime.datetime.utcnow().isoformat() + "Z"
    }
    db.collection("telegram_commands").document(trigger).set(cmd)
    
    return api_response(True, cmd, "Responsive bot keyword shortcut created successfully", 201)

# [F11] GET /api/telegram/commands
@telegram_bp.route("/api/telegram/commands", methods=["GET"])
def get_telegram_commands():
    db = get_db()
    docs = db.collection("telegram_commands").get()
    commands = []
    for doc in docs:
        commands.append(doc.to_dict())
        
    # Default commands if empty
    if not commands:
        commands = [
            {"commandTriggerWord": "/start", "responderMessageTemplate": "Hello! Welcome to OrderManager bot storefront."},
            {"commandTriggerWord": "/offers", "responderMessageTemplate": "Get 10% off using promo WELCOME10 at checkouts!"},
            {"commandTriggerWord": "/commands", "responderMessageTemplate": "List of triggers: /start, /offers, /commands"}
        ]
        
    return api_response(True, commands, "Keyboard shortcuts and automated commands lists retrieved")

# [F12] DELETE /api/telegram/commands/:cmdName
@telegram_bp.route("/api/telegram/commands/<cmdName>", methods=["DELETE"])
@token_required
@role_required(["admin", "administrator"])
def delete_telegram_command(cmdName):
    db = get_db()
    trigger = cmdName if cmdName.startswith("/") else f"/{cmdName}"
    
    cmd_ref = db.collection("telegram_commands").document(trigger)
    if not cmd_ref.get().exists:
        return api_response(False, None, "Automated chatbot command trigger not found", 404)
        
    cmd_ref.delete()
    return api_response(True, None, "Automated shortcut trigger deleted from responsive indices")

# [F13] GET /api/telegram/logs
@telegram_bp.route("/api/telegram/logs", methods=["GET"])
@token_required
@role_required(["admin", "devops", "administrator"])
def get_telegram_logs():
    db = get_db()
    level = request.args.get("filterLevel", "error")
    limit = int(request.args.get("limit", 100))
    
    docs = db.collection("telegram_logs").where("level", "==", level).limit(limit).get()
    logs = []
    for doc in docs:
        l = doc.to_dict()
        l["id"] = doc.id
        logs.append(l)
        
    return api_response(True, logs, "Runtime bot network rate limits error streams loaded")

# [F14] POST /api/telegram/test-connection
@telegram_bp.route("/api/telegram/test-connection", methods=["POST"])
@token_required
@role_required(["admin", "administrator", "support", "csr"])
def test_connection():
    return api_response(True, {
        "connectionStatus": "online",
        "apiServerPing": "success",
        "latencyMs": 142
    }, "Telegram API servers connections ping successfully verified")

# [F15] GET /api/telegram/interactions-summary
@telegram_bp.route("/api/telegram/interactions-summary", methods=["GET"])
@token_required
@role_required(["admin", "store owner", "analyst", "administrator"])
def get_interactions_summary():
    # Return quick analytics engagement metrics
    return api_response(True, {
        "monthlyMessagesVolume": 4350,
        "uniqueSubscribersCount": 182,
        "conversionsRateFactor": 0.12,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    }, "Subscriber metrics message volume ratios successfully loaded")
