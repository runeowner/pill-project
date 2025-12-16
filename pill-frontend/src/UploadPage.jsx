import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./UploadPage.css";
import { Helmet } from "react-helmet";

function UploadPage() {
  const [file, setFile] = useState(null);
  const navigate = useNavigate();

  const handleUpload = async () => {
    if (!file) return alert("파일을 선택하세요!");

    const formData = new FormData();
    formData.append("file", file);
    
  const API_URL = process.env.REACT_APP_API_URL;

   const res = await fetch(`${API_URL}/predict`, {
  method: "POST",
  body: formData,
  });

    const data = await res.json();
    navigate("/results", { state: data });
  };

  return (
    <div className="upload-container">
      <Helmet>
        <title>📸 약 사진 업로드 | Pill Finder</title>
      </Helmet>
      <h1>📸 약 사진 인식</h1>
      <input
        type="file"
        accept="image/*"
        onChange={(e) => setFile(e.target.files[0])}
      />

      <button onClick={handleUpload}>업로드</button>
    </div>
  );
}

export default UploadPage;
