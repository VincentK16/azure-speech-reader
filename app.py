import azure.cognitiveservices.speech as speechsdk
from azure.ai.translation.text import TextTranslationClient
from azure.core.credentials import AzureKeyCredential
import streamlit as st


# Configure the Streamlit page and top-level app description.
st.set_page_config(page_title="Azure Speech Reader", page_icon="🔊", layout="centered")
st.title("Text to Speech with Azure AI Speech")
st.caption("Type text, optionally translate it, and generate spoken audio from the original text.")


# Read credentials from Streamlit secrets.
SPEECH_KEY = st.secrets.get("AZURE_SPEECH_KEY", "")
SPEECH_REGION = st.secrets.get("AZURE_SPEECH_REGION", "")
TRANSLATOR_KEY = st.secrets.get("AZURE_TRANSLATOR_KEY", "")
TRANSLATOR_REGION = st.secrets.get("AZURE_TRANSLATOR_REGION", "")
TRANSLATOR_ENDPOINT = st.secrets.get("AZURE_TRANSLATOR_ENDPOINT", "https://api.cognitive.microsofttranslator.com")

# Warn if speech credentials are missing because Read Aloud depends on them.
if not SPEECH_KEY or not SPEECH_REGION:
    st.warning(
        "Set AZURE_SPEECH_KEY and AZURE_SPEECH_REGION in .streamlit/secrets.toml "
        "before generating audio."
    )

# Translation is optional, so show informational guidance when key is absent.
if not TRANSLATOR_KEY:
    st.info(
        "Translation is optional. To enable it, set AZURE_TRANSLATOR_KEY in "
        ".streamlit/secrets.toml."
    )

# Built-in voice options for quick selection.
preset_voices = [
    "en-US-JennyNeural",
    "en-US-GuyNeural",
    "en-GB-LibbyNeural",
    "en-AU-NatashaNeural",
    "zh-CN-XiaoxiaoNeural",
    "ja-JP-NanamiNeural",
]

voice_mode = st.radio("Voice selection", ["Preset voices", "Custom voice name"], horizontal=True)

# Allow either preset voices or a custom Azure voice name.
if voice_mode == "Preset voices":
    selected_voice = st.selectbox("Choose a voice", preset_voices, index=0)
else:
    selected_voice = st.text_input("Azure voice name", value="en-US-JennyNeural")

# Source text used for both translation and speech synthesis.
text = st.text_area(
    "Text to read aloud",
    value="Hello! This is Azure AI Speech speaking from a Streamlit web app.",
    height=160,
)

# Supported target languages for Azure Translator.
translation_languages = {
    "English": "en",
    "Chinese (Simplified)": "zh-Hans",
    "French": "fr",
    "German": "de",
    "Hindi": "hi",
    "Japanese": "ja",
    "Spanish": "es",
}

target_language_name = st.selectbox("Translate text to", list(translation_languages.keys()), index=0)
target_language_code = translation_languages[target_language_name]

# Persist translated text between reruns after button clicks.
translated_text = st.session_state.get("translated_text", "")

# Translate button action; output is display-only and does not affect speech text.
if st.button("Translate Text"):
    if not text.strip():
        st.error("Please enter some text first.")
    elif not TRANSLATOR_KEY:
        st.error("Missing AZURE_TRANSLATOR_KEY in .streamlit/secrets.toml.")
    else:
        with st.spinner("Translating text..."):
            try:
                client = TextTranslationClient(
                    endpoint=TRANSLATOR_ENDPOINT,
                    credential=AzureKeyCredential(TRANSLATOR_KEY),
                    region=TRANSLATOR_REGION,
                )
                response = client.translate(content=[text], to=[target_language_code])
                translated_text = response[0].translations[0].text
                st.session_state["translated_text"] = translated_text
                st.success(f"Translated to {target_language_name}.")
            except Exception as ex:
                st.error(f"Translation failed: {ex}")

if translated_text:
    st.text_area("Translated text", value=translated_text, height=140, disabled=True)

# Speech output always uses the original input text.
st.caption("Read Aloud always uses the original input text.")

# Read Aloud action to synthesize speech with Azure Speech SDK.
if st.button("Read Aloud", type="primary"):
    if not text.strip():
        st.error("Please enter some text first.")
    elif not selected_voice.strip():
        st.error("Please select or enter a voice name.")
    elif not SPEECH_KEY or not SPEECH_REGION:
        st.error("Missing Azure Speech credentials in .streamlit/secrets.toml.")
    else:
        with st.spinner("Synthesizing speech..."):
            # Configure voice and audio format for generated WAV output.
            speech_config = speechsdk.SpeechConfig(subscription=SPEECH_KEY, region=SPEECH_REGION)
            speech_config.speech_synthesis_voice_name = selected_voice.strip()
            speech_config.set_speech_synthesis_output_format(
                speechsdk.SpeechSynthesisOutputFormat.Riff24Khz16BitMonoPcm
            )

            synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=None)
            result = synthesizer.speak_text_async(text).get()

            # Handle success and cancellation paths from Azure Speech.
            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                st.success(f"Audio generated using voice: {selected_voice.strip()}")
                st.audio(result.audio_data, format="audio/wav")
            elif result.reason == speechsdk.ResultReason.Canceled:
                cancellation = speechsdk.SpeechSynthesisCancellationDetails(result)
                error_text = f"Speech synthesis canceled: {cancellation.reason}."
                if cancellation.error_details:
                    error_text += f" Details: {cancellation.error_details}"
                st.error(error_text)
            else:
                st.error(f"Speech synthesis failed with result reason: {result.reason}")