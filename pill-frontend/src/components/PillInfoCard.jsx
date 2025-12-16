import React from "react";
import "./PillInfoCard.css";

function PillInfoCard({ predicted_code, confidence, pill_info, explanation }) {
  return (
    <div className="pill-card">
      <h2>예측 코드: {predicted_code}</h2>
      <p>신뢰도: {(confidence * 100).toFixed(2)}%</p>

      {pill_info ? (
        <>
          {pill_info.drugImage && (
            <img
              src={pill_info.drugImage}
              alt="약 이미지"
              className="pill-image"
            />
          )}

          <h3>약 정보</h3>
          <p><strong>제품명:</strong> {pill_info.itemName}</p>
          <p><strong>식약처 코드:</strong> {pill_info.itemSeq}</p>


          <h3>💊 설명</h3>
          {explanation ? (
            <div className="explanation-box">
              {explanation.split("\n").map((line, idx) => (
                <p key={idx}>{line}</p>
              ))}
            </div>
          ) : (
            <p>설명이 제공되지 않았습니다.</p>
          )}
        </>
      ) : (
        <p>매핑된 약 정보가 없습니다.</p>
      )}
    </div>
  );
}

export default PillInfoCard;
