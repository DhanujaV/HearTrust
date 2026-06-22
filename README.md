# HearTrust: AI-Powered Scam Call Detector

> **Hear the Truth. Trust the Call.**

HearTrust is an advanced cybersecurity dashboard designed to protect users from phone scams. By combining automatic speech transcription (via **OpenAI Whisper Tiny**) and voice authenticity simulation, HearTrust helps identify deceptive communication patterns, urgent requests, and synthetic AI-generated voice clones.

---

## 🚀 Key Features

1. **Audio File Upload**: Upload call recordings in `.wav` or `.mp3` formats.
2. **AI Speech Transcription**: Integrates OpenAI's Whisper Tiny model for local automatic speech recognition.
3. **Scam Pattern & Keyword Scanning**: Analyzes transcriptions for critical phishing keywords:
   - `otp`, `transfer`, `money`, `accident`, `urgent`, `bank`, `share password`, `immediately`, `loan`, `account blocked`, `emergency`
4. **Scam Classification**: Detects 5 major categories of voice scams:
   - *Fake Emergency Scam*
   - *OTP Scam*
   - *Bank Impersonation Scam*
   - *Financial Transfer Scam*
   - *Suspicious Call*
5. **AI Voice Authenticity Detection**:
   - Detects whether the voice print is likely human or synthetic AI-generated.
   - Files containing the word `"fake"` in their filename (e.g., `fake_audio.mp3`) trigger the **AI-Generated Voice** detection (85% synthetic probability).
   - Other files are processed as **Human Voice** (10% synthetic probability).
6. **Actionable Cyber Dashboard**:
   - Dynamic **Risk Score** calculation based on active warning signals.
   - Comprehensive **Risk Factors** list highlighting emotional manipulation, urgency, and OTP requests.
   - **Safety Recommendations** to guide the user on critical steps to avoid falling victim.
7. **Robust Fallback / Demo Mode**:
   - In systems lacking `ffmpeg` or deep learning hardware, HearTrust provides a seamless interactive workspace allowing users to select preloaded sample transcripts or paste custom phone text.

---

## 🛠️ Installation & Setup

### Prerequisites
- **Python 3.8 - 3.11**
- **FFmpeg** (Recommended for Whisper Audio Processing)
  - *Windows*: Install via Chocolatey (`choco install ffmpeg`) or download from [ffmpeg.org](https://ffmpeg.org/) and add it to your system path.
  - *macOS*: `brew install ffmpeg`
  - *Linux*: `sudo apt install ffmpeg`

### Quick Start

1. **Clone or navigate to the directory**:
   ```bash
   cd HearTrust
   ```

2. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

---

## 🧪 Testing Scenarios

Use these test configurations to verify the app's scam detection functionality:

| Scenario Name | Filename Hint | Transcript Keywords / Preset | Expected Scam Category | Risk Level |
| :--- | :--- | :--- | :--- | :--- |
| **Urgent Bank Fraud** | `normal_caller.wav` | "This is your **bank** calling. Your account is **blocked** unless you **transfer** the **money** **immediately**." | **Bank Impersonation Scam** | 🟠 High (70%) |
| **AI Voice OTP Hijack** | `fake_voice.mp3` | "Please **share password** or tell me the **otp** code that was just sent to your phone." | **OTP Scam** | 🔴 Critical (99%) |
| **Fake Emergency** | `fake_relative.wav` | "I was in an **accident**! This is an **emergency**, I need you to send **money** right away." | **Fake Emergency Scam** | 🔴 Critical (95%) |
| **Normal Call** | `clean_talk.mp3` | "Hey, just calling to catch up on our plans for dinner tonight. See you soon!" | **Safe Call / Low Risk** | 🟢 Low (5%) |

---

## 🛡️ Cybersecurity Recommendations
- **Verify Independently**: Always hang up and call the official customer care number on the back of your card.
- **Never Share OTPs**: Banks will never ask you for one-time passwords, passwords, or PINs.
- **Don't Transfer Under Pressure**: Real emergency responders or financial authorities do not demand instant transfers.
