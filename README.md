# Voice Bot

### An Emotionally Intelligent AI Voice Companion for Children

Voice Bot is an AI-powered voice companion designed for children aged 6–10 who spend time at home without constant adult supervision.

The project explores how artificial intelligence, natural language processing, speech technologies and embedded systems can come together to create a conversational companion that provides children with comfort, learning support and a sense of companionship — with the long-term vision of allowing the companion to communicate in a familiar parental voice.

---

## The Idea

Children who spend time alone at home may experience boredom, loneliness or difficulty with everyday tasks. Voice Bot aims to address this through an interactive, voice-first AI companion that children can naturally talk to.

Rather than functioning as a conventional smart speaker, the goal is to develop a system that can understand conversational context, respond empathetically, recognise emotional cues and provide age-appropriate interactions.

The project places particular emphasis on responsible AI, child safety and privacy.

## Research and Exploration

The development of Voice Bot involves research across several areas of artificial intelligence and voice technology.

### 1. Large Language Models (LLMs)

Exploring conversational AI models capable of generating natural, context-aware and child-friendly responses.

Models and platforms explored include:

- Google Gemini
- Meta Llama
- Anthropic Claude
- Ollama and locally hosted language models

The research considers conversational quality, latency, API costs, accessibility and safety when selecting an appropriate model.

### 2. Speech and Emotion Recognition

Exploring how a system can identify emotional cues from a child's voice and use them to make conversations more empathetic.

Research and experimentation include:

- RAVDESS — an audio-visual emotional speech and song dataset.
- MFCC (Mel-Frequency Cepstral Coefficients) for audio feature extraction.
- Support Vector Machine (SVM) models for emotion classification.
- Speech emotion recognition and its potential integration with conversational AI.

### 3. Voice Interaction and Speech Generation

Researching speech-to-text and text-to-speech technologies to enable natural, real-time conversations.

An important part of the vision is exploring personalised voice generation, including the possibility of a familiar parental voice, subject to appropriate consent and safeguards.

### 4. Embedded Systems

Exploring how AI voice capabilities can be brought into a compact, dedicated physical device.

The ESP32-S3 is being considered as the hardware foundation for the prototype, with a Python-based backend supporting the AI and voice-processing components.

---

## Proposed Technology Stack

| Component | Technology |
|---|---|
| Hardware | ESP32-S3 |
| Backend | Python, FastAPI |
| Conversational AI | Google Gemini API |
| Frontend | React, Vite |
| Emotion Recognition | Python, MFCC, SVM |
| Speech Processing | Speech-to-Text and Text-to-Speech technologies |

*The technology stack is evolving as development and experimentation continue.*

---

## Future Development

The long-term vision for Voice Bot includes:

- **Emotion-aware conversations:** Recognising emotional cues and adapting responses accordingly.
- **Personalised voice interaction:** Exploring a familiar parental voice for a more comforting experience.
- **Learning assistance:** Helping children with questions, stories, simple explanations and educational activities.
- **Context-aware companionship:** Supporting more natural conversations while maintaining age-appropriate boundaries.
- **Dedicated physical device:** Developing a compact voice companion powered by embedded hardware.
- **Child safety mechanisms:** Building safeguards, privacy-conscious data handling and appropriate parental controls into the system.

---

## Our Vision

To create more than just an AI assistant — a thoughtful, emotionally aware companion that makes technology feel a little more human.

Voice Bot aims to explore how artificial intelligence can move beyond simply answering questions and become a meaningful part of a child's everyday experience.

---

## Project Status

**Research and Development — Ongoing.**

Voice Bot is currently an evolving research and development project. Its architecture, capabilities and implementation are actively being explored and refined.

---

## Intellectual Property and Copyright

© 2027 [Your Copyright Name]. All rights reserved.

Voice Bot, including its original source code, documentation, research, designs, concepts and associated materials, is the intellectual property of its creator, unless otherwise stated.

This repository is publicly available for viewing and project documentation purposes. Public availability does not grant permission to copy, reproduce, modify, redistribute, publish or commercially exploit any part of this project without prior written permission from the copyright holder.

No licence is granted for reuse of the project's original materials unless explicitly authorised in writing.

For permissions or collaboration enquiries, please contact the copyright holder.