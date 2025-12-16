import React from "react";
import { useLocation, useNavigate } from "react-router-dom";
import PillInfoCard from "./components/PillInfoCard";
import "./ResultsPage.css";
import { Helmet } from "react-helmet";

function ResultsPage() {
  const { state } = useLocation();
  const navigate = useNavigate();

  if (!state) return <div>잘못된 접근입니다.</div>;

  const { predicted_code, confidence, pill_info, explanation } = state;

  return (
    <div className="result-container">
      <Helmet>
      <title>인식 결과 | Pill Finder</title>
      </Helmet>
      <h1>🔍 인식 결과</h1>

      <PillInfoCard
        predicted_code={predicted_code}
        confidence={confidence}
        pill_info={pill_info}
        explanation={explanation}
      />

      <button className="back-btn" onClick={() => navigate("/")}>
        ⬅ 다시 업로드
      </button>
    </div>
  );
}

export default ResultsPage;
