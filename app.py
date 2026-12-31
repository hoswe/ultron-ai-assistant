"""ULTRON — a small desktop chat client for OpenAI-compatible APIs."""

import json
import threading
import urllib.error
import urllib.request
import tkinter as tk
from tkinter import messagebox, ttk


SYSTEM_PROMPT = (
    "You are ULTRON, a helpful, clear, and friendly personal AI assistant. "
    "Be honest when you are unsure and keep answers practical."
)


class UltronApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ULTRON Assistant")
        self.root.geometry("820x650")
        self.root.minsize(620, 480)
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.busy = False
        self._build_ui()

    def _build_ui(self):
        self.root.configure(bg="#10151d")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", background="#10151d", foreground="#e7edf5")
        style.configure("TButton", padding=(12, 7))
        style.configure("TEntry", fieldbackground="#18212d", foreground="#e7edf5")

        header = ttk.Frame(self.root, padding=(18, 14))
        header.pack(fill="x")
        ttk.Label(header, text="ULTRON", font=("Segoe UI", 19, "bold")).pack(side="left")
        ttk.Label(header, text="PERSONAL AI", font=("Segoe UI", 9, "bold")).pack(side="left", padx=12, pady=(7, 0))
        ttk.Button(header, text="New chat", command=self.new_chat).pack(side="right")

        settings = ttk.LabelFrame(self.root, text=" API connection ", padding=10)
        settings.pack(fill="x", padx=18, pady=(0, 10))
        settings.columnconfigure(1, weight=1)
        ttk.Label(settings, text="API URL").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=3)
        self.url = tk.StringVar(value="https://api.groq.com/openai/v1/chat/completions")
        ttk.Entry(settings, textvariable=self.url).grid(row=0, column=1, sticky="ew", pady=3)
        ttk.Label(settings, text="Model").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=3)
        self.model = tk.StringVar()
        ttk.Entry(settings, textvariable=self.model).grid(row=1, column=1, sticky="ew", pady=3)
        ttk.Label(settings, text="API key").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=3)
        self.api_key = tk.StringVar()
        ttk.Entry(settings, textvariable=self.api_key, show="•").grid(row=2, column=1, sticky="ew", pady=3)
        ttk.Label(settings, text="Key stays in memory for this session.", foreground="#9aa8b8").grid(row=3, column=1, sticky="w", pady=(3, 0))

        self.chat = tk.Text(self.root, wrap="word", state="disabled", bg="#151d27", fg="#e7edf5",
                            insertbackground="#e7edf5", relief="flat", padx=18, pady=16,
                            font=("Segoe UI", 11), spacing3=7)
        self.chat.pack(fill="both", expand=True, padx=18, pady=(0, 10))
        self.chat.tag_configure("you", foreground="#64d8cb", font=("Segoe UI", 10, "bold"))
        self.chat.tag_configure("ultron", foreground="#91b9ff", font=("Segoe UI", 10, "bold"))
        self.chat.tag_configure("body", foreground="#e7edf5")
        self._append("ultron", "ULTRON", "Ready when you are. Add your API key and model above, then send a message.")

        bottom = ttk.Frame(self.root, padding=(18, 0, 18, 16))
        bottom.pack(fill="x")
        bottom.columnconfigure(0, weight=1)
        self.prompt = tk.Text(bottom, height=3, wrap="word", bg="#18212d", fg="#e7edf5",
                              insertbackground="#e7edf5", relief="flat", padx=10, pady=8,
                              font=("Segoe UI", 11))
        self.prompt.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.prompt.bind("<Control-Return>", self._send_event)
        self.send_button = ttk.Button(bottom, text="Send", command=self.send)
        self.send_button.grid(row=0, column=1, sticky="s")
        ttk.Label(bottom, text="Ctrl + Enter to send").grid(row=1, column=0, sticky="w", pady=(5, 0))

    def _append(self, tag, label, text):
        self.chat.configure(state="normal")
        self.chat.insert("end", label + "\n", tag)
        self.chat.insert("end", text.strip() + "\n\n", "body")
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def _send_event(self, _event):
        self.send()
        return "break"

    def send(self):
        if self.busy:
            return
        prompt = self.prompt.get("1.0", "end").strip()
        url, model, key = self.url.get().strip(), self.model.get().strip(), self.api_key.get().strip()
        if not prompt:
            return
        if not url or not model or not key:
            messagebox.showinfo("Connection settings", "Enter the API URL, model name, and API key first.")
            return
        self.prompt.delete("1.0", "end")
        self._append("you", "YOU", prompt)
        self.history.append({"role": "user", "content": prompt})
        self.busy = True
        self.send_button.configure(state="disabled", text="Thinking…")
        threading.Thread(target=self._request, args=(url, model, key), daemon=True).start()

    def _request(self, url, model, key):
        payload = json.dumps({"model": model, "messages": self.history, "stream": False}).encode("utf-8")
        request = urllib.request.Request(url, data=payload, headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/json"
        }, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                data = json.loads(response.read().decode("utf-8"))
            answer = data["choices"][0]["message"]["content"]
            self.history.append({"role": "assistant", "content": answer})
            self.root.after(0, self._finish, answer, None)
        except urllib.error.HTTPError as exc:
            details = exc.read().decode("utf-8", errors="replace")[:1000]
            self.root.after(0, self._finish, None, f"API error ({exc.code}): {details}")
        except Exception as exc:
            self.root.after(0, self._finish, None, f"Could not reach the API: {exc}")

    def _finish(self, answer, error):
        if error:
            self._append("ultron", "ULTRON · CONNECTION ISSUE", error)
            if self.history and self.history[-1]["role"] == "user":
                self.history.pop()
        else:
            self._append("ultron", "ULTRON", answer)
        self.busy = False
        self.send_button.configure(state="normal", text="Send")
        self.prompt.focus_set()

    def new_chat(self):
        if self.busy:
            return
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")
        self._append("ultron", "ULTRON", "New conversation started.")


if __name__ == "__main__":
    window = tk.Tk()
    UltronApp(window)
    window.mainloop()
