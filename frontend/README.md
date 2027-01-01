

# AI-Powered Voice Companion for Children

An AI-powered voice companion designed to provide children aged 6–10 with interactive, engaging and age-appropriate conversations.

## Project Overview

The project aims to develop a smart, voice-based companion that combines embedded systems, TinyML and cloud-based conversational AI.

Unlike traditional voice assistants that primarily execute predefined commands, this companion aims to support natural conversations, interactive storytelling, educational activities and personalised experiences.

## Proposed Architecture

We are exploring a hybrid edge-cloud architecture consisting of:

- **Hardware:** ESP32-S3
- **Edge AI:** ESP-SR and TinyML
- **Cloud AI:** Google Gemini API (under evaluation)
- **Backend:** Python and FastAPI
- **Communication:** Wi-Fi, HTTPS and WebSockets
- **Speech Processing:** Speech-to-Text (STT) and Text-to-Speech (TTS)

## Key Features (Planned)

- Natural, voice-based conversations.
- Interactive storytelling and educational activities.
- Age-appropriate responses.
- Wake-word detection for hands-free interaction.
- Context-aware conversations.
- Parental controls and privacy-focused features.
- Basic offline functionality for selected commands.

## Current Development Status

**Phase: Research and Hardware Prototyping**

Current progress includes:

- Researching Large Language Models (LLMs), Small Language Models (SLMs) and TinyML.
- Exploring the feasibility of integrating Gemini as the cloud-based conversational intelligence layer.
- Studying hybrid edge-cloud architecture.
- Researching wake-word detection, Voice Activity Detection (VAD) and Acoustic Echo Cancellation (AEC).
- Identifying preliminary hardware and software requirements.
- Planning the initial ESP32-S3 hardware prototype.

## Technology Stack

| Component | Technology |
|---|---|
| Microcontroller | ESP32-S3 |
| Embedded AI | ESP-SR / TinyML |
| Conversational AI | Google Gemini API |
| Backend | Python, FastAPI |
| Communication | Wi-Fi, HTTPS, WebSockets |
| Database | PostgreSQL (under consideration) |

## Development Roadmap

The development process will involve:

1. Setting up the ESP32-S3 development environment.
2. Testing microphone input and speaker output.
3. Exploring wake-word detection and audio processing.
4. Establishing Wi-Fi connectivity.
5. Developing the backend communication pipeline.
6. Integrating cloud-based conversational AI.
7. Implementing child-safety and parental-control mechanisms.
8. Testing and refining the complete voice interaction system.

## Privacy and Safety

Child safety and privacy are central to the project. The proposed system will explore:

- Parental consent and controls.
- Age-appropriate response handling.
- Secure communication.
- Data minimisation.
- Physical microphone mute functionality.
- Responsible handling of children's voice data.

## Project Status

This project is currently in the research and development stage. The architecture, hardware components and technology stack are subject to refinement as experimentation and prototyping progress.

