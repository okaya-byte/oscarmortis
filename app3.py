from flask import Flask, request, render_template_string
import random
import os
import time

app = Flask(__name__)

# -----------------------------
# GLOBAL VERİLER
# -----------------------------
gorevler = []
tahta = [""] * 9

start_time = None
elapsed = 0
running = False

# -----------------------------
# ORTA TASARIM
# -----------------------------
base_style = """
<style>
body{
    margin:0;
    font-family:Arial;
    background:linear-gradient(135deg,#0f2027,#203a43,#2c5364);
    color:white;
    text-align:center;
}

.container{
    display:flex;
    flex-direction:column;
    justify-content:center;
    align-items:center;
    min-height:100vh;
}

input, button{
    padding:10px;
    margin:5px;
    border:none;
    border-radius:10px;
}

button{
    cursor:pointer;
    background:#222;
    color:white;
}

button:hover{
    background:#444;
}

a{
    color:yellow;
    margin:5px;
}
</style>
"""

# -----------------------------
# HESAP MAKİNESİ
# -----------------------------
@app.route("/", methods=["GET", "POST"])
def hesap():
    sonuc = ""

    if request.method == "POST":
        a = float(request.form["a"])
        b = float(request.form["b"])
        sonuc = a + b

    return f"""
    <html>
    <head>{base_style}</head>
    <body>
    <div class="container">

    <h1>Hesap Makinesi</h1>

    <form method="POST">
        <input name="a" placeholder="1. sayı">
        <input name="b" placeholder="2. sayı">
        <button>Topla</button>
    </form>

    <h2>Sonuç: {sonuc}</h2>

    <a href="/todo">ToDo</a> |
    <a href="/xox">XOX</a> |
    <a href="/timer">Timer</a>

    </div>
    </body>
    </html>
    """

# -----------------------------
# TO DO
# -----------------------------
@app.route("/todo", methods=["GET", "POST"])
def todo():

    if request.method == "POST":
        if "gorev" in request.form:
            gorevler.append(request.form["gorev"])

        if "done" in request.form:
            i = int(request.form["done"])
            if 0 <= i < len(gorevler):
                gorevler.pop(i)

    liste = ""
    for i, g in enumerate(gorevler):
        liste += f"""
        <div>
            {g}
            <form method="POST" style="display:inline;">
                <button name="done" value="{i}">Bitti</button>
            </form>
        </div>
        """

    return f"""
    <html>
    <head>{base_style}</head>
    <body>
    <div class="container">

    <h1>ToDo List</h1>

    <form method="POST">
        <input name="gorev" placeholder="Görev yaz">
        <button>Ekle</button>
    </form>

    <div>{liste}</div>

    <a href="/">Hesap</a> |
    <a href="/xox">XOX</a> |
    <a href="/timer">Timer</a>

    </div>
    </body>
    </html>
    """

# -----------------------------
# XOX
# -----------------------------
def kazandi_mi(sembol):
    kazanma = [
        [0,1,2],[3,4,5],[6,7,8],
        [0,3,6],[1,4,7],[2,5,8],
        [0,4,8],[2,4,6]
    ]

    for k in kazanma:
        if tahta[k[0]] == tahta[k[1]] == tahta[k[2]] == sembol:
            return True
    return False

xox_html = """
<html>
<head>{{style}}</head>
<body>
<div class="container">

<h1>XOX Yapay Zeka</h1>

<form method="POST">
{% for i in range(9) %}
<button name="hamle" value="{{i}}">{{ tahta[i] }}</button>
{% if i % 3 == 2 %}<br>{% endif %}
{% endfor %}
</form>

<h2>{{ mesaj }}</h2>

<a href="/">Hesap</a> |
<a href="/todo">ToDo</a> |
<a href="/timer">Timer</a>

</div>
</body>
</html>
"""

@app.route("/xox", methods=["GET", "POST"])
def xox():
    global tahta
    mesaj = ""

    if request.method == "POST":
        hamle = int(request.form["hamle"])

        if tahta[hamle] == "":
            tahta[hamle] = "X"

            if kazandi_mi("X"):
                mesaj = "Kazandın!"
                tahta = [""] * 9

            elif "" not in tahta:
                mesaj = "Berabere!"
                tahta = [""] * 9

            else:
                bos = [i for i in range(9) if tahta[i] == ""]
                ai = random.choice(bos)
                tahta[ai] = "O"

                if kazandi_mi("O"):
                    mesaj = "Yapay zeka kazandı!"
                    tahta = [""] * 9

    return render_template_string(xox_html, tahta=tahta, mesaj=mesaj, style=base_style)

# -----------------------------
# TIMER (DÜZELTİLMİŞ)
# -----------------------------
@app.route("/timer")
def timer():
    global elapsed, start_time, running

    if running:
        elapsed = time.time() - start_time

    return f"""
    <html>
    <head>{base_style}</head>
    <body>
    <div class="container">

    <h1>Timer</h1>

    <h2>{int(elapsed)} saniye</h2>

    <form method="POST" action="/timer/start">
        <button>Başlat</button>
    </form>

    <form method="POST" action="/timer/stop">
        <button>Durdur</button>
    </form>

    <form method="POST" action="/timer/reset">
        <button>Sıfırla</button>
    </form>

    <a href="/">Hesap</a> |
    <a href="/todo">ToDo</a> |
    <a href="/xox">XOX</a>

    </div>
    </body>
    </html>
    """

@app.route("/timer/start", methods=["POST"])
def start():
    global running, start_time, elapsed

    if not running:
        start_time = time.time() - elapsed
        running = True

    return timer()

@app.route("/timer/stop", methods=["POST"])
def stop():
    global running
    running = False
    return timer()

@app.route("/timer/reset", methods=["POST"])
def reset():
    global running, elapsed
    running = False
    elapsed = 0
    return timer()

# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)