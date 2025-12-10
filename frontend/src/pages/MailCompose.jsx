import React, { useState } from "react";
import axios from "../utils/axios";
import Header from "../components/Header";
import Sidebar from "../components/Sidebar";
import "./MailCompose.css";

const MailCompose = () => {
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");
  const [status, setStatus] = useState("");

  const handleSend = async () => {
    if (!subject || !message) {
      setStatus("⚠️ Please enter both subject and message.");
      return;
    }

    try {
      const response = await axios.post("/mail/send", {
        subject,
        message,
        sender: "user@test.com",       // ✅ Example sender (replace with logged-in user)
        receiver: "admin@system.com",  // ✅ Example receiver (can add dropdown later)
      });

      setStatus("✅ Mail sent successfully!");
      setSubject("");
      setMessage("");
    } catch (error) {
      console.error("Mail send failed:", error);
      setStatus("❌ Failed to send mail.");
    }
  };

  return (
    <div className="mail-page">
    
      <div className="mail-main">
        <Header title="Compose Mail" />
        <div className="mail-form">
          <input
            type="text"
            placeholder="Enter subject"
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
          />
          <textarea
            placeholder="Enter message"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
          />
          <button onClick={handleSend}>Send</button>
          {status && <p className="status">{status}</p>}
        </div>
      </div>
    </div>
  );
};

export default MailCompose;
