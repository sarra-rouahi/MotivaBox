# 🤖 MotivaBox – AI Motivational Companion

MotivaBox is an AI-powered interactive companion that generates motivational messages in response to user interaction.

When the touch sensor is activated, the application generates an inspirational message using a fine-tuned language model, displays it on an OLED screen, and converts it into speech for audio playback.

---

## ✨ Features

- 👆 Touch sensor interaction
- 🤖 AI-generated motivational messages
- 📺 OLED display output
- 🔊 Text-to-Speech audio playback
- ⚡ Real-time inference
- 🧠 Fine-tuned Transformer language model

---

## 🏗️ System Architecture

```text
          Touch Sensor
                │
                ▼
      Python Application
                │
                ▼
     Fine-Tuned GPT-2 Model
                │
      ┌─────────┴─────────┐
      ▼                   ▼
 OLED Display       Text-to-Speech
      │                   │
      └─────────┬─────────┘
                ▼
           Speaker Output
```

---

## 🛠️ Technologies

- Python
- PyTorch
- Hugging Face Transformers
- ESP32
- SSD1306 OLED Display
- TTP223 Touch Sensor
- Text-to-Speech (gTTS)
- Arduino


## 🚀 How It Works

1. The user touches the touch sensor.
2. The Python application detects the interaction.
3. The fine-tuned GPT-2 model generates a motivational message.
4. The generated text is displayed on the OLED screen.
5. The same message is converted to speech.
6. The audio is played through the connected speaker.

---

## ⚙️ Installation

Clone the repository

```bash
git clone https://github.com/sarra-rouahi/MotivaBox.git
cd MotivaBox
```

Create a virtual environment

```bash
python -m venv venv
```

Activate it

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

Install the required packages

```bash
pip install -r requirements.txt
```

Run the application

```bash
python server.py
```

---

## 🔮 Future Improvements


- Multi-language support
- Personalized motivational messages
- Mobile application
- Wireless communication
- Animated OLED interface

---

## 👩‍💻 Author

**Sarra Rouahi**

Engineering Student | Artificial Intelligence & Embedded Systems


