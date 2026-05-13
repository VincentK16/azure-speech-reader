# Streamlit Azure Speech Reader

This app lets users enter text, optionally translate it using Azure AI Translator, choose an Azure AI Speech voice, and listen to generated speech from the original input text.

## Prerequisites

- Python 3.9+
- An Azure AI Speech resource
- Speech key and region from Azure
- Azure AI Translator credentials (optional, for translation feature)

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Set environment variables.

Create `.streamlit/secrets.toml` with your Azure credentials:

```toml
AZURE_SPEECH_KEY = "<your-speech-key>"
AZURE_SPEECH_REGION = "<your-speech-region>"
AZURE_TRANSLATOR_KEY = "<your-translator-key>"
AZURE_TRANSLATOR_REGION = "global"
AZURE_TRANSLATOR_ENDPOINT = "https://api.cognitive.microsofttranslator.com"
```

Notes for Translator auth:

- `AZURE_TRANSLATOR_REGION` is commonly `global` for Translator resources.
- If your Translator resource uses a custom domain, set `AZURE_TRANSLATOR_ENDPOINT` to that endpoint.
- If you see `401001`, verify you are using a Translator key (not Speech key) and the correct region.

An example file is included at `.streamlit/secrets.toml.example`.

## Features

- `Translate Text` translates the current input text and shows the result in the app.
- `Read Aloud` always synthesizes audio from the original input text (not the translated output).

## Run

```bash
streamlit run app.py
```

Then open the local URL shown by Streamlit.