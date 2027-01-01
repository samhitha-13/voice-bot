import { useRef, useState } from "react";
import "./App.css";

function App() {
  const [message, setMessage] = useState("");
  const [reply, setReply] = useState("");
  const [callActive, setCallActive] = useState(false);
  const [status, setStatus] = useState("Ready to call");
  const [emotion, setEmotion] = useState("NEUTRAL");
  const [riskLevel, setRiskLevel] = useState("NORMAL");
  const [intent, setIntent] = useState("GENERAL");
  const [thinking, setThinking] = useState(false);

  const callActiveRef = useRef(false);
  const recognitionRef = useRef(null);

  // =========================
  // MOM SPEAKS
  // =========================

  const speakReply = (text) => {
    if (!text) return;

    setStatus("Mom is speaking");

    const speech = new SpeechSynthesisUtterance(text);

    const voices = window.speechSynthesis.getVoices();
    console.log(voices);

    const femaleVoice =
      voices.find((v) => v.name.includes("Google UK English Female")) ||
      voices.find((v) => v.name.includes("Microsoft Heera")) ||
      voices.find((v) => v.name.includes("Microsoft Zira")) ||
      voices.find((v) => v.name.includes("Sonia")) ||
      voices.find((v) => v.name.toLowerCase().includes("female")) ||
      voices.find((v) => v.lang === "en-IN");

    if (femaleVoice) {
      speech.voice = femaleVoice;
    }

    speech.lang = "en-IN";
    speech.rate = 0.95;
    speech.pitch = 1.1;

    speech.onend = () => {
      if (callActiveRef.current) {
        setStatus("Listening");
        setTimeout(() => {
          startListening();
        }, 600);
      } else {
        setStatus("Ready to call");
      }
    };

    speech.onerror = () => {
      if (callActiveRef.current) {
        setTimeout(() => {
          startListening();
        }, 600);
      }
    };

    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(speech);
  };  

  // =========================
  // SEND MESSAGE
  // =========================

  const sendMessage = async (textToSend, speakAnswer = true) => {
    console.log("sendMessage CALLED");
    const text = (textToSend || message).trim();

    console.log("TEXT =", text);
    console.log("THINKING =", thinking);

    if (!text || thinking) return;

    try {
      setThinking(true);
      setStatus("Mom is thinking");
      console.log("ABOUT TO FETCH");
      console.log("Sending:", text);
      const response = await fetch("http://localhost:8000/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: text,
        }),
      });
      console.log("STATUS =", response.status);

      if (!response.ok) {
        throw new Error(`Server returned ${response.status}`);
      }

      const data = await response.json();

      setReply(data.mom_replied || "");
      setEmotion(data.emotion || "NEUTRAL");
      setRiskLevel(data.risk_level || "NORMAL");
      setIntent(data.intent || "GENERAL");

      if (speakAnswer) {
        speakReply(data.mom_replied);
      } else {
        setStatus(callActiveRef.current ? "Connected" : "Ready to call");
      }
    } catch (error) {
      console.error("FULL ERROR:", error);

      alert(error.message);

      setReply(error.message);

      setStatus("Connection error");
    } finally {
      setThinking(false);
    }
  };

  // =========================
  // LISTEN
  // =========================

  const startListening = () => {
    if (!callActiveRef.current) return;

    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      alert(
        "Speech recognition is not supported in this browser. Try Chrome."
      );

      endCall();
      return;
    }

    if (recognitionRef.current) {
      return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;

    recognitionRef.current = recognition;

    recognition.onstart = () => {
      setStatus("Listening");
    };

    recognition.onresult = (event) => {
      const spokenText = event.results[0][0].transcript;

      setMessage(spokenText);

      recognitionRef.current = null;

      sendMessage(spokenText, true);
    };

    recognition.onerror = (event) => {
      console.error("Speech recognition error:", event.error);

      recognitionRef.current = null;

      if (
        callActiveRef.current &&
        event.error !== "not-allowed" &&
        event.error !== "service-not-allowed"
      ) {
        setStatus("Listening");

        setTimeout(() => {
          startListening();
        }, 1000);
      } else if (event.error === "not-allowed") {
        setStatus("Microphone permission needed");
      }
    };

    recognition.onend = () => {
      recognitionRef.current = null;
    };

    try {
      recognition.start();
    } catch (error) {
      console.error("Could not start microphone:", error);
    }
  };

  // =========================
  // START CALL
  // =========================

  const startCall = () => {
    callActiveRef.current = true;

    setCallActive(true);
    setStatus("Connecting");
    setMessage("");
    setReply("");

    setTimeout(() => {
      startListening();
    }, 700);
  };

  // =========================
  // END CALL
  // =========================

  const endCall = () => {
    callActiveRef.current = false;

    setCallActive(false);
    setStatus("Call ended");

    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch {
        // Recognition was already stopped
      }

      recognitionRef.current = null;
    }

    window.speechSynthesis.cancel();
  };

  // =========================
  // CLEAR MEMORY
  // =========================

  const resetConversation = async () => {
    try {
      await fetch("http://127.0.0.1:8000/reset", {
        method: "POST",
      });

      setMessage("");
      setReply("");
      setEmotion("NEUTRAL");
      setRiskLevel("NORMAL");
      setIntent("GENERAL");
      setStatus(callActiveRef.current ? "Connected" : "Memory cleared");
    } catch (error) {
      console.error(error);
      setStatus("Could not clear memory");
    }
  };

  // =========================
  // SILENT TEST
  // =========================

  const handleSilentSend = () => {
    sendMessage(message, false);
    setMessage("");
  };

  return (
    <main className="app">
      <section className="phone">
        <div className="topBar">
          <div>
            <span className="eyebrow">VOICE COMPANION</span>
            <h1>Mom</h1>
          </div>

          <div
            className={`connection ${callActive ? "online" : ""
              }`}
          >
            <span className="statusDot"></span>
            {callActive ? "Connected" : "Offline"}
          </div>
        </div>

        <section className="callArea">
          <div
            className={`avatarRing ${status === "Listening" ? "listening" : ""
              } ${status === "Mom is speaking" ? "speaking" : ""
              }`}
          >
            <div className="avatar">M</div>
          </div>

          <h2>
            {callActive ? "Mom" : "Ready when you are"}
          </h2>

          <p className="callStatus">
            {thinking ? "Thinking..." : status}
          </p>

          {callActive && (
            <div className="wave">
              <span></span>
              <span></span>
              <span></span>
              <span></span>
              <span></span>
            </div>
          )}

          <div className="callControls">
            {!callActive ? (
              <button
                className="callButton"
                onClick={startCall}
              >
                <span>☎</span>
                Call Mom
              </button>
            ) : (
              <button
                className="endButton"
                onClick={endCall}
              >
                <span>×</span>
                End Call
              </button>
            )}
          </div>
        </section>

        <section className="conversation">
          <div className="sectionHeading">
            <div>
              <span className="eyebrow">LIVE CONVERSATION</span>
              <h3>Transcript</h3>
            </div>

            <button
              className="clearButton"
              onClick={resetConversation}
            >
              Clear memory
            </button>
          </div>

          <div className="messages">
            {!message && !reply && (
              <p className="emptyState">
                Start a call or use silent test mode below.
              </p>
            )}

            {message && (
              <div className="message childMessage">
                <span className="messageName">You</span>
                <p>{message}</p>
              </div>
            )}

            {reply && (
              <div className="message momMessage">
                <span className="messageName">Mom</span>
                <p>{reply}</p>
              </div>
            )}
          </div>
        </section>

        <section className="analysisPanel">
          <span className="eyebrow">AI ANALYSIS</span>

          <div className="analysisGrid">
            <div className="analysisCard">
              <span>Emotion</span>
              <strong>{emotion}</strong>
            </div>

            <div className="analysisCard">
              <span>Intent</span>
              <strong>{intent}</strong>
            </div>

            <div
              className={`analysisCard ${riskLevel !== "NORMAL" ? "danger" : ""
                }`}
            >
              <span>Safety</span>
              <strong>{riskLevel}</strong>
            </div>
          </div>
        </section>

        <section className="silentMode">
          <div>
            <span className="eyebrow">DEVELOPER MODE</span>
            <h3>Silent Test</h3>
            <p>
              Test the AI without using your microphone or speakers.
            </p>
          </div>

          <textarea
            value={message}
            onChange={(event) =>
              setMessage(event.target.value)
            }
            placeholder="Type something the child might say..."
          />

          <button
            className="sendButton"
            onClick={handleSilentSend}
            disabled={thinking || !message.trim()}
          >
            {thinking ? "Thinking..." : "Send Test Message"}
          </button>
        </section>
      </section>
    </main>
  );
}

export default App; 