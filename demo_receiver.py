# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify, render_template_string
import os
from dotenv import load_dotenv
from collections import deque

load_dotenv()  # load variables from .env if present

app = Flask(__name__)

# Load API key from environment (fallback to the example local secret)
API_KEY = os.getenv('API_KEY', 'my-local-secret')

# Keep last 10 events in memory
recent_events = deque(maxlen=10)

# Simple HTML template that just shows active status and recent events
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>InsightCore Bridge Receiver</title>
    <style>
        body { 
            font-family: Arial; 
            max-width: 800px; 
            margin: 20px auto; 
            background: #f5f5f5; 
        }
        .container { 
            background: white; 
            padding: 20px; 
            border-radius: 8px; 
            box-shadow: 0 2px 4px rgba(0,0,0,0.1); 
        }
        h1 { 
            color: #2196F3; 
            border-bottom: 2px solid #2196F3; 
            padding-bottom: 10px; 
        }
        .status { 
            padding: 10px; 
            border-radius: 4px; 
            margin: 10px 0; 
        }
        .success { 
            background: #d4edda; 
            color: #155724; 
        }
        pre { 
            background: #f8f9fa; 
            padding: 15px; 
            border-radius: 4px; 
            overflow-x: auto; 
        }
        .events { 
            margin-top: 20px; 
            border-top: 1px solid #dee2e6; 
            padding-top: 20px; 
        }
        .card {
            margin-top: 20px;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 4px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>InsightCore Bridge Receiver</h1>
        <div class="status success">
            í¿¢ Ready to receive events (auth required)
        </div>
        <div class="events">
            <h2>Recent Events</h2>
            <div id="eventLog">
                <em>Waiting for events...</em>
            </div>
        </div>
        <div class="card">
            <h3>API Usage</h3>
            <p>To send events, use POST /receiver with:</p>
            <pre>Authorization: Bearer my-local-secret</pre>
            <p>Example curl command:</p>
            <pre>curl -X POST http://localhost:5000/receiver \\
    -H "Authorization: Bearer my-local-secret" \\
    -H "Content-Type: application/json" \\
    -d '{"message": "test event"}'</pre>
        </div>
    </div>
    <script>
        async function checkEvents() {
            try {
                const res = await fetch('/events');
                const events = await res.json();
                const eventLog = document.getElementById('eventLog');
                if (events && events.length) {
                    eventLog.innerHTML = events.map(evt => 
                        `<pre>${JSON.stringify(evt, null, 2)}</pre>`
                    ).join('\n');
                }
            } catch (err) {
                console.error('Error checking events:', err);
            }
        }
        setInterval(checkEvents, 2000);
    </script>
</body>
</html>
'''

@app.route('/')
def root():
    """Show receiver status page"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/events')
def get_events():
    """Return recent events"""
    return jsonify(list(recent_events))

@app.route('/receiver', methods=['POST'])
def receiver():
    """Receive and process events with API key auth"""
    auth = request.headers.get('Authorization', '')
    if not auth.startswith('Bearer ') or auth.split()[1] != API_KEY:
        return jsonify({"error": "Invalid API key"}), 401

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    # Store event (if single) or events (if batch)
    if isinstance(data, list):
        for event in data:
            recent_events.appendleft(event)
    else:
        recent_events.appendleft(data)

    print(f"Received: {data}")
    return jsonify({"success": True, "message": "Event(s) received"})

if __name__ == '__main__':
    app.run(port=5000)
