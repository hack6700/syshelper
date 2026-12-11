from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import os, time

app = Flask(__name__)
CORS(app)

state = {
    "client_connected": False,
    "last_command": None,
    "outputs": []
}

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>SysHelper</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { background: #121212; color: #00ff00; font-family: monospace; padding: 20px; }
        #terminal { background: #000; padding: 15px; height: 400px; overflow-y: scroll; border: 1px solid #333; white-space: pre-wrap; }
        input[type="text"] { width: 80%; padding: 10px; background: #222; color: #0f0; border: none; outline: none; margin-top: 10px; }
        button { padding: 10px; background: #333; color: #0f0; border: none; cursor: pointer; }
        #status { margin-bottom: 10px; color: #ffaa00; }
    </style>
</head>
<body>
    <h3>SysHelper Web Panel</h3>
    <div id="status">Ожидание ПК...</div>
    <div id="terminal"></div>
    <input type="text" id="cmd" placeholder="Введите команду..." onkeypress="if(event.key==='Enter') sendCmd()">
    <button onclick="sendCmd()">Отправить</button>
    <script>
        function updateStatus() {
            fetch('/api/status').then(r=>r.json()).then(d=>{
                let st = document.getElementById('status');
                if(d.connected) { st.innerText="ПК Подключен"; st.style.color="#0f0"; }
                else { st.innerText="Ожидание ПК..."; st.style.color="#ff0"; }
            });
        }
        function poll() {
            fetch('/api/output').then(r=>r.json()).then(d=>{
                let term = document.getElementById('terminal');
                d.outputs.forEach(msg => {
                    term.innerText += "\\n" + msg;
                });
                term.scrollTop = term.scrollHeight;
            });
            setTimeout(poll, 1000);
        }
        function sendCmd() {
            let cmd = document.getElementById('cmd').value;
            if(!cmd) return;
            fetch('/api/command', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({cmd: cmd})
            });
            document.getElementById('cmd').value = "";
            document.getElementById('terminal').innerText += "\\n> " + cmd;
        }
        setInterval(updateStatus, 3000);
        poll();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/status')
def status():
    return jsonify({"connected": state["client_connected"]})

@app.route('/api/command', methods=['POST'])
def send_command():
    data = request.json
    state["last_command"] = data.get("cmd")
    return jsonify({"ok": True})

@app.route('/api/output')
def get_output():
    outs = state["outputs"]
    state["outputs"] = []
    return jsonify({"outputs": outs})

@app.route('/client/poll', methods=['POST'])
def client_poll():
    state["client_connected"] = True
    if state["last_command"]:
        cmd = state["last_command"]
        state["last_command"] = None
        return jsonify({"command": cmd})
    return jsonify({"command": None})

@app.route('/client/result', methods=['POST'])
def client_result():
    data = request.json
    state["outputs"].append(data.get("output"))
    return jsonify({"ok": True})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)