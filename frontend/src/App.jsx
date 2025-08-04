import React, { useState } from 'react';
import './App.css';

function App() {
  const [inputText, setInputText] = useState('');
  const [corrections, setCorrections] = useState([]);

  const handleCheck = async () => {
    const response = await fetch('http://localhost:8000/spellcheck', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: inputText }),
    });

    const data = await response.json();
    console.log("✅ 받은 교정 결과:", data);
    setCorrections(data.corrections);
  };

  // 유니코드 안전하게 문자열 자르기 (한글 포함)
  const getUnicodeSafeSlice = (str, start, end) => {
    return Array.from(str).slice(start, end).join('');
  };

  const renderCorrectedText = () => {
    if (corrections.length === 0) return inputText;

    const chars = Array.from(inputText);
    let result = [];
    let lastIndex = 0;

    try {
      corrections.forEach((correction, index) => {
        const { start, end, suggestion } = correction;

        if (start < 0 || end > chars.length || start >= end) return;

        if (lastIndex < start) {
          result.push(<span key={`normal-${index}`}>{getUnicodeSafeSlice(inputText, lastIndex, start)}</span>);
        }

        result.push(
          <span key={`error-${index}`} className="underline tooltip">
            {getUnicodeSafeSlice(inputText, start, end)}
            <span className="tooltiptext">{suggestion}</span>
          </span>
        );

        lastIndex = end;
      });

      if (lastIndex < chars.length) {
        result.push(<span key="tail">{getUnicodeSafeSlice(inputText, lastIndex, chars.length)}</span>);
      }

      return result;
    } catch (error) {
      console.error("렌더링 오류:", error);
      return inputText;
    }
  };

  return (
    <div className="container">
      <h2>맞춤법 교정기</h2>
      <textarea
        rows="6"
        value={inputText}
        onChange={(e) => setInputText(e.target.value)}
        placeholder="검사할 텍스트를 입력하세요"
        spellCheck={false}
      />
      <button onClick={handleCheck}>검사하기</button>
      <div className="result">{renderCorrectedText()}</div>
    </div>
  );
}

export default App;


