"""buddy.ini: the settings, with defaults for anything left out."""

import configparser
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_FILE = os.path.join(HERE, "buddy.ini")


def _on(v):
    return str(v).strip().lower() in ("1", "on", "yes", "true")


def _url(v):
    """'192.168.4.2' -> 'http://192.168.4.2' (an address without http:// is fine)."""
    v = v.strip().rstrip("/")
    return v if not v or "://" in v else "http://" + v


def load(path=CONFIG_FILE):
    # Windows hides extensions: "buddy.ini" typed in Explorer can be buddy.ini.ini or .txt.
    found = next((p for p in (path, path + ".ini", path + ".txt") if os.path.isfile(p)), None)
    if not found:
        sys.exit(f"Missing {path}: copy buddy.example.ini to buddy.ini and fill it in.")
    cp = configparser.ConfigParser(interpolation=None)
    cp.read(found, encoding="utf-8-sig")
    if "buddy" not in cp:
        sys.exit(f"{found} has no [buddy] line at the top: copy buddy.example.ini again.")
    c = cp["buddy"]
    g = lambda k, d="": c.get(k, d).strip()
    return {
        "owner": g("owner_name", "my owner"),
        # Brain
        "ollama": _url(g("ollama_url", "http://localhost:11434")),
        "chat_model": g("chat_model", "qwen3:4b-instruct"),
        # The same as Home Assistant's Ollama "context window size", so the
        # desk Buddy and the PC share one loaded copy of the model.
        "context_size": int(g("context_size", "8192")),
        "personality_file": os.path.join(HERE, g("personality_file", "personality.txt")),
        # Ears
        "whisper_model": g("whisper_model", "large-v3-turbo"),
        "whisper_device": g("whisper_device", "auto").lower(),  # auto, cuda or cpu
        "language": g("language", "en"),
        "wake_word": g("wake_word", "hey_jarvis"),  # an openWakeWord model name or .onnx file; off = click only
        "wake_threshold": float(g("wake_threshold", "0.5")),
        "follow_up": _on(g("follow_up", "on")),
        # Follow-ups (no "Hey Buddy") only from your voice (needs voice ID)
        "follow_up_only_you": _on(g("follow_up_only_you", "on")),
        "mic": g("microphone", ""),        # part of the device name, or empty for Windows' default
        "speaker": g("speaker", ""),
        # Voice
        "kokoro_host": g("kokoro_host", "localhost"),
        "kokoro_port": int(g("kokoro_port", "10210")),
        "voice": g("voice", "af_heart"),
        "volume": max(0, min(300, int(g("volume", "100")))),
        # Other apps' volume while he talks, in % of what it was (100 = leave them)
        "duck_others": max(0, min(100, int(g("duck_others", "40")))),
        # More programs never to turn down (e.g. one all sound goes through), comma-separated
        "duck_skip": [x.strip() for x in g("duck_skip", "").split(",") if x.strip()],
        "chime": _on(g("chime", "on")),  # a short chime when he starts listening
        "pause_media": _on(g("pause_media", "on")),  # pause YouTube/Spotify while you talk to him
        "pc_awareness": _on(g("pc_awareness", "on")),  # the window in front, what's playing, the screen
        "ignore_pc_audio": _on(g("ignore_pc_audio", "on")),  # what the PC plays isn't you
        # Home Assistant's MQTT broker: memory notes shared with the desk Buddy
        # Home Assistant, for your devices (lights, switches, locks...)
        "ha_url": _url(g("ha_url", "")),
        "ha_token": g("ha_token", ""),
        "ha_agent": g("ha_agent", ""),
        "mqtt_host": g("mqtt_host", ""),
        "mqtt_port": int(g("mqtt_port", "1883")),
        "mqtt_user": g("mqtt_user", ""),
        "mqtt_password": g("mqtt_password", ""),
        # Tools: web search (SearXNG), weather (Open-Meteo), looking (webcam + vision model)
        "search_url": _url(g("search_url", "")),
        "weather_place": g("weather_place", ""),
        "units": g("units", "us").lower(),
        "vision_model": g("vision_model", ""),
        "camera_index": int(g("camera_index", "0")),
        # Only answer when the webcam sees you at the desk, facing him
        "need_to_see_you": _on(g("need_to_see_you", "on")),
        # Buddy on your phone (through Tailscale): the port on this PC, 0 = off
        "web_port": int(g("web_port", "8770") or 0),
        # Things he should never bring up, not even in a joke (coffee, when you don't drink it)
        "never_mention": [w.strip() for w in g("never_mention", "").split(",") if w.strip()],
        # Voice ID (tools/voiceid in the desk Buddy's project): who's talking
        "voice_id_url": _url(g("voice_id_url", "")),
        # Buddy's eyes (shared diary)
        "eyes_diary": g("eyes_diary", ""),
        # Window
        "window_width": max(160, int(g("window_width", "320"))),
        "always_on_top": _on(g("always_on_top", "on")),
        # on, off, or auto: no window while he's on the Trofeo screen
        "window": g("window", "auto").lower(),
        # His face on a Thermalright Trofeo Vision 9.16" screen too
        "trofeo": _on(g("trofeo_screen", "off")),
        "trofeo_rotate": g("trofeo_rotate", "auto"),
        "trofeo_orientation": g("trofeo_orientation", "portrait").lower(),
        "trofeo_fps": int(g("trofeo_fps", "20")),
        # Temperatures averaged over this many seconds (spikes smoothed); 0 = as they are
        "trofeo_temp_average": max(0, int(g("trofeo_temp_average", "20") or 0)),
        # A program to start once he has the screen (one that would take it first)
        "start_after_screen": g("start_after_screen", ""),
    }
