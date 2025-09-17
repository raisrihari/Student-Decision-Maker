from flask import Flask, render_template, request, session, redirect, url_for
from chatbot_logic import DecisionChatbot # Import our chatbot logic
import os
from flask import g

app = Flask(__name__)
app.secret_key = os.urandom(24) # Used for session management, crucial for Flask

# Initialize the chatbot (one instance per application run, session will manage history)
chatbot = DecisionChatbot()
chat_histories = {}  # dictionary keyed by session ID or IP

@app.before_request
def load_chat_history():
    if 'user_id' not in session:
        session['user_id'] = os.urandom(16).hex()
    g.user_id = session['user_id']
    if g.user_id not in chat_histories:
        chat_histories[g.user_id] = []

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        user_message = request.form["user_message"]
        if user_message.lower() == "/reset":
            chat_histories[g.user_id] = []
            chatbot.reset_chat()
            return redirect(url_for('index'))

        chat_histories[g.user_id].append({"role": "user", "parts": [user_message]})
        bot_response = chatbot.get_decision(user_message)
        chat_histories[g.user_id].append({"role": "model", "parts": [bot_response]})

    display_history = chat_histories[g.user_id]
    return render_template("index.html", chat_history=display_history)



if __name__ == "__main__":
    app.run(debug=True) # debug=True allows for auto-reloading on code changesx