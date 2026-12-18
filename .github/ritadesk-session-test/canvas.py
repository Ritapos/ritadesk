import json
import secrets
import tkinter as tk
from pathlib import Path

state = Path("/tmp/ritadesk-test")
first = bytes((175 + secrets.randbelow(70), 35 + secrets.randbelow(50), 70 + secrets.randbelow(60))).hex()
second = bytes((20 + secrets.randbelow(50), 155 + secrets.randbelow(70), 70 + secrets.randbelow(60))).hex()
assert first != second
nonce = secrets.token_hex(5)
root = tk.Tk()
root.title("RitaDesk QA desktop")
root.attributes("-fullscreen", True)
canvas = tk.Canvas(root, bg="#0032a1", highlightthickness=0)
canvas.pack(fill="both", expand=True)
canvas.create_text(400, 150, text="RitaDesk support session", fill="white", font=("DejaVu Sans", 25))
canvas.create_text(400, 215, text=nonce, fill="white", font=("DejaVu Sans Mono", 23))
button = canvas.create_rectangle(220, 300, 580, 405, fill="#" + first, outline="")
caption = canvas.create_text(400, 353, text="Confirm remote input", fill="white", font=("DejaVu Sans", 18))
def confirm(event):
    if not (220 <= event.x <= 580 and 300 <= event.y <= 405):
        return
    canvas.itemconfigure(button, fill="#" + second)
    canvas.itemconfigure(caption, text="Remote input received")
    (state / "receipt").write_text(nonce)
canvas.bind("<Button-1>", confirm)
(state / "challenge").write_text(json.dumps({"nonce": nonce, "first": first, "second": second}))
root.mainloop()
