# ULTRON Assistant

A small desktop chat assistant built with Python and Tkinter. It connects to an OpenAI-compatible chat API, so the app itself has no subscription or package dependencies. API access depends on the provider and its current free-tier limits.

## Run it

1. Install Python 3.10 or newer. On Windows, select the option to install Tcl/Tk if the installer offers it.
2. Download or clone this repository.
3. In the project folder, run:

   ```powershell
   python app.py
   ```

4. In ULTRON, enter an API URL, a model name supported by your provider, and your API key.
5. Type a message and press **Send**. Press **Ctrl+Enter** to send from the message box.

## Free cloud API

The app starts with Groq's OpenAI-compatible chat endpoint as a convenience. Create an account and API key with a provider that offers a free developer tier, then enter a model currently available to your account. Provider quotas and model names can change. Check the provider's current dashboard and terms before use.

The API key is kept in memory only while the app is open. It is not written to this repository or saved by the app. Do not share your key or commit it to GitHub.

## GitHub

This folder is ready to initialize as a Git repository. To publish it, create an empty repository on GitHub, then run the commands shown by GitHub for pushing an existing repository. Keep API keys out of commits.

## Notes

- Conversation history is held in memory and sent to the configured provider with each message.
- The app requires an internet connection and a valid API key.
- Free API access can have rate, model, and usage limits.

## License

MIT. See [LICENSE](LICENSE).
