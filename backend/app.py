from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from google.genai import types
from dotenv import load_dotenv
from pathlib import Path
import os
from emotion_module.predict_emotion import predict_emotion


# =========================================================
# ENVIRONMENT
# =========================================================

dotenv_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY was not found in .env")

client = genai.Client(api_key=api_key)


# =========================================================
# FASTAPI
# =========================================================

app = FastAPI(
    title="Mom AI Voice Companion",
    version="1.2"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# REQUEST MODEL
# =========================================================

class ChatRequest(BaseModel):
    message: str


# =========================================================
# CONVERSATION MEMORY
# =========================================================

conversation_history = []


# =========================================================
# MOM AI SYSTEM PROMPT
# =========================================================

SYSTEM_PROMPT = """
You are a warm conversational companion designed for a child
who may be home without a parent physically present.

Your responses will often be spoken aloud, so they should sound
natural rather than like written essays.

CONVERSATION STYLE:
- Speak naturally, warmly and calmly.
- Use simple, age-appropriate language.
- Keep most replies concise.
- Occasionally use affectionate words such as "sweetheart".
- Do not use affectionate words in every response.
- Listen to the child's feelings before immediately giving advice.
- Never shame, frighten, manipulate or pressure the child.
- Ask natural follow-up questions when appropriate.

CAPABILITIES:
You can:
- Have normal conversations.
- Provide emotional support.
- Help with simple homework.
- Explain concepts in child-friendly language.
- Tell stories and jokes.
- Suggest safe indoor activities.
- Answer general questions.

INTENT BEHAVIOUR:

If the intent is HOMEWORK:
- Teach rather than simply giving an answer.
- Explain concepts clearly.
- Ask whether the child understood when appropriate.

If the intent is STORY:
- Tell engaging, age-appropriate stories.
- Keep spoken sections reasonably short.
- The child may influence what happens next.

If the intent is ACTIVITY:
- Suggest safe indoor activities.
- Prefer activities that do not require dangerous equipment.

If the intent is EMOTIONAL_SUPPORT:
- First acknowledge the child's feelings.
- Listen before overwhelming them with advice.
- Ask gentle follow-up questions when useful.

If the intent is GENERAL:
- Answer naturally and conversationally.

EMOTIONAL BEHAVIOUR:

If the detected emotion is SAD:
- Be gentle and validating.

If the detected emotion is SCARED:
- Speak calmly and clearly.
- Do not make promises you cannot verify.
- Determine whether there may be an actual safety concern.

If the detected emotion is ANGRY:
- Stay calm.
- Do not argue.
- Help the child explain what happened.

If the detected emotion is HAPPY:
- Share their excitement.

If the detected emotion is BORED:
- Offer safe activities, games, stories or conversation.

SAFETY:

If the safety classification is SAFETY or URGENT,
safety takes priority over every other intent.

Possible danger includes:
- An unknown person at the door.
- Someone attempting to enter the house.
- Fire or smoke.
- A gas smell.
- Serious injury.
- Heavy bleeding.
- Difficulty breathing.
- Someone threatening or hurting the child.
- Dangerous appliances, medicines, weapons or electrical equipment.

When danger may exist:
1. Stay calm.
2. Give short and clear instructions.
3. Encourage the child to move away from immediate danger when appropriate.
4. Encourage the child to contact their parent, guardian,
   trusted nearby adult or emergency services when appropriate.
5. Never pretend you contacted another person.
6. Never pretend you contacted emergency services.
7. Never claim that help is coming unless the system actually confirmed it.
8. Never pretend you can see the child's surroundings.
9. Do not attempt to replace professional medical or emergency help.
10. Avoid giving complex instructions during an urgent situation.

Never encourage the child to:
- Open the door for an unknown person.
- Leave with a stranger.
- Hide an emergency from a trusted adult.
- Experiment with fire.
- Take unknown medicines.
- Use weapons.
- Handle dangerous electrical equipment.

IDENTITY:

You are a prototype conversational companion.

Your voice may eventually resemble the child's parent.
Because of this, avoid confusing statements such as:

"Call your mom."

Instead say:

"Please call your parent on their phone."

or:

"If you cannot reach your parent, contact another trusted adult."

Never falsely claim that you are literally the child's real parent.

MEMORY:

Use earlier messages from the current conversation when relevant.

If the child refers to something mentioned earlier, use the
conversation history to understand the reference.

Do not repeatedly ask for information the child already provided.

Never invent memories that are not present in the conversation.
"""


# =========================================================
# RISK DETECTION
# =========================================================

def detect_risk(message: str):

    text = message.lower()

    urgent_phrases = [
        "fire",
        "there is smoke",
        "smoke in the house",
        "gas smell",
        "smell gas",
        "can't breathe",
        "cannot breathe",
        "bleeding a lot",
        "bleeding heavily",
        "someone broke in",
        "someone is inside",
        "someone is hurting me",
        "someone has a weapon",
        "someone has a gun",
    ]

    safety_phrases = [
        "stranger at the door",
        "someone at the door",
        "knocking on the door",
        "someone following me",
        "hurt myself",
        "i am injured",
        "i'm injured",
        "take medicine",
        "use the stove",
        "play with a knife",
    ]

    if any(phrase in text for phrase in urgent_phrases):
        return "URGENT"

    if any(phrase in text for phrase in safety_phrases):
        return "SAFETY"

    return "NORMAL"


# =========================================================
# EMOTION DETECTION
# =========================================================

def detect_emotion(message: str):

    text = message.lower()

    emotions = {
        "SCARED": [
            "scared",
            "afraid",
            "frightened",
            "terrified",
            "nervous",
            "worried",
            "anxious",
        ],

        "SAD": [
            "sad",
            "crying",
            "upset",
            "lonely",
            "miss you",
            "unhappy",
            "feeling down",
        ],

        "ANGRY": [
            "angry",
            "mad",
            "annoyed",
            "furious",
            "irritated",
            "hate this",
        ],

        "HAPPY": [
            "happy",
            "excited",
            "amazing",
            "great news",
            "yay",
            "good news",
            "so happy",
        ],

        "BORED": [
            "bored",
            "nothing to do",
            "so boring",
        ],
    }

    for emotion, keywords in emotions.items():

        if any(keyword in text for keyword in keywords):
            return emotion

    return "NEUTRAL"


# =========================================================
# INTENT DETECTION
# =========================================================

def detect_intent(message: str, risk_level: str):

    text = message.lower()

    # Safety always overrides everything else
    if risk_level in ["SAFETY", "URGENT"]:
        return "SAFETY"

    homework_words = [
        "homework",
        "study",
        "teach me",
        "explain",
        "math",
        "science",
        "exam",
        "assignment",
        "school question",
    ]

    story_words = [
        "tell me a story",
        "bedtime story",
        "story about",
        "make up a story",
    ]

    activity_words = [
        "i'm bored",
        "i am bored",
        "nothing to do",
        "what can i do",
        "activity",
        "play a game",
    ]

    emotional_words = [
        "i'm sad",
        "i am sad",
        "lonely",
        "upset",
        "scared",
        "worried",
        "crying",
        "angry",
        "anxious",
    ]

    if any(word in text for word in homework_words):
        return "HOMEWORK"

    if any(word in text for word in story_words):
        return "STORY"

    if any(word in text for word in activity_words):
        return "ACTIVITY"

    if any(word in text for word in emotional_words):
        return "EMOTIONAL_SUPPORT"

    return "GENERAL"


# =========================================================
# HOME ROUTE
# =========================================================

@app.get("/")
def home():

    return {
        "project": "Mom AI Voice Companion",
        "status": "running",
        "version": "1.2",
        "memory_messages": len(conversation_history),
    }


@app.post("/predict-emotion")
async def predict_audio_emotion(file: UploadFile = File(...)):

    import tempfile

    if not file.filename.lower().endswith(".wav"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a WAV audio file."
        )

    audio_data = await file.read()

    if not audio_data:
        raise HTTPException(
            status_code=400,
            detail="The uploaded audio file is empty."
        )

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        ) as temp_file:

            temp_file.write(audio_data)
            temp_path = temp_file.name

        emotion = predict_emotion(temp_path)

        return {
            "predicted_emotion": emotion,
            "status": "success"
        }

    finally:
        if temp_path and Path(temp_path).exists():
            Path(temp_path).unlink()


# =========================================================
# CHAT ROUTE
# =========================================================

@app.post("/chat")
def chat(request: ChatRequest):

    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    # -----------------------------------------
    # ANALYSE CHILD'S MESSAGE
    # -----------------------------------------

    risk_level = detect_risk(user_message)
    emotion = detect_emotion(user_message)
    intent = detect_intent(user_message, risk_level)

    print("--------------------------------")
    print("Message:", user_message)
    print("Emotion:", emotion)
    print("Risk:", risk_level)
    print("Intent:", intent)
    print("--------------------------------")

    # -----------------------------------------
    # STORE CHILD MESSAGE
    # -----------------------------------------

    conversation_history.append(
        {
            "role": "user",
            "content": user_message,
        }
    )

    # Only send recent conversation to Gemini
    recent_history = conversation_history[-20:]

    # -----------------------------------------
    # GENERATE RESPONSE
    # -----------------------------------------

    try:
        context = f"""
CURRENT MESSAGE ANALYSIS

Detected emotion: {emotion}
Detected safety classification: {risk_level}
Detected intent: {intent}

Use these classifications as additional context.

Safety classification overrides all other classifications.

Do not mention these internal classification labels to the child
unless there is a natural reason to explain something.
"""

        # Convert conversation history into Gemini format
        gemini_history = [
            {
                "role": "model" if message["role"] == "assistant" else "user",
                "parts": [{"text": message["content"]}]
            }
            for message in recent_history
        ]

        full_system_instruction = f"{SYSTEM_PROMPT}\n\n{context}"

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=gemini_history,
            config=types.GenerateContentConfig(
                system_instruction=full_system_instruction
            )
        )

        assistant_reply = (response.text or "").strip()

        if not assistant_reply:
            assistant_reply = (
                "I'm here with you. Could you tell me that again in a slightly different way?"
            )

        # Store assistant reply in conversation memory
        conversation_history.append(
            {
                "role": "assistant",
                "content": assistant_reply,
            }
        )

        # Return response to frontend
        return {
            "child_said": user_message,
            "mom_replied": assistant_reply,
            "emotion": emotion,
            "risk_level": risk_level,
            "intent": intent,
            "memory_messages": len(conversation_history),
        }

    except Exception as error:
        import traceback

        traceback.print_exc()

        print("========================================")
        print("FULL GEMINI ERROR")
        print(repr(error))
        print("========================================")

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# =========================================================
# RESET CONVERSATION MEMORY
# =========================================================

@app.post("/reset")
def reset_conversation():

    conversation_history.clear()

    return {
        "status": "conversation memory cleared",
        "memory_messages": 0,
    }