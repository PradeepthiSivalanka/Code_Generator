import os
from flask import Flask, request, render_template_string, redirect, url_for
from groq import Groq

app = Flask(__name__)

# Store history in memory
history = []

# Safely load API key
api_key = os.environ.get("GROQ_API_KEY")

client = None
if api_key:
    client = Groq(api_key=api_key)


def generate_code(prompt, language):
    if not client:
        return "⚠️ Error: GROQ_API_KEY is not set in Replit Secrets."

    full_prompt = f"""
You are an expert {language} programming assistant.

Write the correct {language} code.

IMPORTANT:
- Explain the logic using comments inside the code.
- Do NOT give explanation outside the code.
- Only return properly formatted {language} code.

User Request: {prompt}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": full_prompt}]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ API Error: {str(e)}"


HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Code Generator</title>
    <style>
        body { font-family: 'Segoe UI'; background: #121212; color: #e0e0e0; padding: 40px; }
        .container { max-width: 900px; margin: auto; }
        textarea { width: 100%; height: 120px; border-radius: 8px; padding: 15px; font-size: 16px; background: #1e1e1e; color: white; border: 1px solid #333; margin-bottom: 10px; }
        select { padding: 10px; border-radius: 5px; background: #1e1e1e; color: white; border: 1px solid #333; margin-bottom: 10px; }
        button { padding: 8px 16px; background: #00ff88; border: none; color: #121212; cursor: pointer; font-size: 14px; font-weight: bold; border-radius: 5px; margin: 5px 0; }
        button:hover { background: #00cc6a; }
        .output { margin-top: 20px; background: #1e1e1e; padding: 20px; border-radius: 8px; white-space: pre-wrap; border: 1px solid #333; font-family: monospace; }
        .history-box { margin-top: 40px; background: #1a1a1a; padding: 20px; border-radius: 8px; }
        .history-item { border-bottom: 1px solid #333; padding: 10px 0; }
        .delete-btn { background: red; color: white; }
        h2 { color: #00ff88; }
    </style>
</head>
<body>
<div class="container">
    <h2>🚀 AI Code Generator</h2>

    <form method="POST">
        <textarea name="prompt" placeholder="Example: Write a program to add two numbers" required></textarea>
        <br>
        <select name="language">
            <option value="Python">Python</option>
            <option value="Java">Java</option>
            <option value="C">C</option>
            <option value="C++">C++</option>
            <option value="JavaScript">JavaScript</option>
        </select>
        <br>
        <button type="submit">Generate Code</button>
    </form>

    {% if output %}
    <div class="output">{{ output }}</div>
    {% endif %}

    {% if history %}
    <div class="history-box">
        <h3>🕒 History</h3>
        {% for item in history %}
        <div class="history-item">
            <strong>Prompt:</strong> {{ item.prompt }} <br>
            <strong>Language:</strong> {{ item.language }} <br>
            <a href="/delete/{{ loop.index0 }}">
                <button class="delete-btn">Delete</button>
            </a>
        </div>
        {% endfor %}
        <a href="/clear">
            <button class="delete-btn">Clear All History</button>
        </a>
    </div>
    {% endif %}
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():
    output = None
    if request.method == "POST":
        user_input = request.form["prompt"]
        language = request.form["language"]
        output = generate_code(user_input, language)

        # Save to history
        history.append({
            "prompt": user_input,
            "language": language
        })

    return render_template_string(HTML, output=output, history=history)


@app.route("/delete/<int:index>")
def delete(index):
    if 0 <= index < len(history):
        history.pop(index)
    return redirect(url_for("home"))


@app.route("/clear")
def clear():
    history.clear()
    return redirect(url_for("home"))



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 3000)))

