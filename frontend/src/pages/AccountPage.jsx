import React, { useState, useEffect } from "react";
import axios from "../utils/axios";
import "./AccountPage.css"; // 👈 Import normal CSS

const AccountPage = () => {
  const [formData, setFormData] = useState({
    email: "",
    name: "",
    phone: "",
    address: "",
    country: "",
    state: "",
    city: "",
    zip: "",
    profile_image: null,
  });
  const [activeTab, setActiveTab] = useState("General");
  const [editing, setEditing] = useState(false);
  const [profileImagePreview, setProfileImagePreview] = useState(null);

  useEffect(() => {
    fetchAccountData();
  }, []);

  const getAuthHeaders = () => {
    const token = localStorage.getItem("access_token");
    return { Authorization: `Bearer ${token}` };
  };

  const fetchAccountData = async () => {
    try {
      const res = await axios.get("/account/me", { headers: getAuthHeaders() });
      setFormData(res.data);
      if (res.data.profile_image) {
        setProfileImagePreview(`/account/me/download-profile-image`);
      } else {
        setProfileImagePreview(null);
      }
    } catch (error) {
      console.error("Error fetching account data:", error);
      alert("❌ Failed to fetch account data. Try logging in again.");
    }
  };

  const handleInputChange = (e) =>
    setFormData({ ...formData, [e.target.name]: e.target.value });

  const handleSave = async () => {
    try {
      await axios.put("/account/me", formData, { headers: getAuthHeaders() });
      setEditing(false);
      fetchAccountData();
      alert("✅ Account details saved successfully!");
    } catch (error) {
      console.error("Error saving account:", error);
      alert("❌ Failed to save account details!");
    }
  };

  const handleCancel = () => {
    setEditing(false);
    fetchAccountData();
  };

  const handleImageUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formDataObj = new FormData();
    formDataObj.append("file", file);

    try {
      await axios.post("/account/me/upload-profile-image", formDataObj, {
        headers: {
          "Content-Type": "multipart/form-data",
          ...getAuthHeaders(),
        },
      });
      alert("✅ Profile image updated!");
      fetchAccountData();
    } catch (error) {
      console.error("Error uploading image:", error);
      alert("❌ Failed to upload image!");
    }
  };

  const tabs = ["General", "Billing", "Notifications", "Security"];

  return (
    <div className="account-container">
      {/* Header */}
      <div className="account-header">
        <div>
          <h2>Account</h2>
          <p>Dashboard / User / Account</p>
        </div>
        <span className="status-badge">Paid</span>
      </div>

      {/* Tabs */}
      <div className="account-tabs">
        {tabs.map((tab) => (
          <button
            key={tab}
            className={`tab-button ${activeTab === tab ? "active" : ""}`}
            onClick={() => setActiveTab(tab)}
          >
            {tab}
          </button>
        ))}
      </div>

      {/* General Tab */}
      {activeTab === "General" && (
        <div className="account-section">
          {/* Profile Image */}
          <div className="profile-section">
            <img
              src={profileImagePreview || "https://via.placeholder.com/100"}
              alt="Profile"
              className="profile-image"
            />
            {editing && (
              <label className="upload-btn">
                Upload Photo
                <input
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={handleImageUpload}
                />
              </label>
            )}
          </div>

          {/* Form */}
          <div className="form-grid">
            {[
              "name",
              "phone",
              "email",
              "address",
              "country",
              "state",
              "city",
              "zip",
            ].map((field) => (
              <div className="form-group" key={field}>
                <label>
                  {field === "zip" ? "Zip Code" : field.charAt(0).toUpperCase() + field.slice(1)}
                </label>
                <input
                  type={field === "email" ? "email" : "text"}
                  name={field}
                  value={formData[field] || ""}
                  onChange={handleInputChange}
                  disabled={!editing || field === "email"}
                  className={`form-input ${editing ? "editable" : "readonly"}`}
                />
              </div>
            ))}
          </div>

          {/* Buttons */}
          <div className="button-group">
            {!editing ? (
              <button className="btn edit-btn" onClick={() => setEditing(true)}>
                Edit
              </button>
            ) : (
              <>
                <button className="btn save-btn" onClick={handleSave}>
                  Save
                </button>
                <button className="btn cancel-btn" onClick={handleCancel}>
                  Cancel
                </button>
              </>
            )}
          </div>
        </div>
      )}

      {/* Placeholder for Other Tabs */}
      {activeTab !== "General" && (
        <div className="coming-soon">
          <p>{activeTab} settings coming soon...</p>
        </div>
      )}
    </div>
  );
};

export default AccountPage;
