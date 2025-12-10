import React, { useState } from "react";
import axios from "../utils/axios"; // Centralized Axios instance
import styles from "./LoginPage.module.css";
import illustration from "../assets/login-illustration.png";
import { useNavigate } from "react-router-dom";

const LoginPage = () => {
  const [email, setEmail] = useState("user@example.com"); // default user
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      // OAuth2PasswordRequestForm expects form-urlencoded
      const formData = new URLSearchParams();
      formData.append("username", email); // must be 'username'
      formData.append("password", password);

      const response = await axios.post("/auth/login", formData, {
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
      });

      // Save tokens in localStorage
      localStorage.setItem("access_token", response.data.access_token);
      localStorage.setItem("refresh_token", response.data.refresh_token);

      // Redirect to dashboard
      navigate("/dashboard");
    } catch (err) {
      console.error(err.response || err);
      setError(err.response?.data?.detail || "Login failed. Check credentials.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.left}>
        <img src="/logo192.png" alt="Logo" className={styles.logo} />
        <h1>Hi, Welcome back</h1>
        <p>AI Eyes, Human Insights</p>
        <img src={illustration} alt="Illustration" className={styles.illustration} />
      </div>
      <div className={styles.right}>
        <div className={styles.formCard}>
          <h2>Sign in to your account</h2>
          <form onSubmit={handleSubmit}>
            <label>Email address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
            <div className={styles.passwordRow}>
              <label>Password</label>
              <span className={styles.forgot}>Forgot password?</span>
            </div>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
            {error && <p style={{ color: "red", marginTop: "5px" }}>{error}</p>}
            <button type="submit" disabled={loading}>
              {loading ? "Signing in..." : "Sign in"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
