import React, { useState } from "react";

const QuizDisplay = ({ quizData }) => {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedOption, setSelectedOption] = useState(null);
  const [isAnswered, setIsAnswered] = useState(false);
  const [score, setScore] = useState(0);
  const [showResults, setShowResults] = useState(false);
  console.log(quizData);

  if (!quizData || !quizData.quiz || quizData.quiz.length === 0) {
    return <p className="text-gray-500 text-center">No quiz data available.</p>;
  }

  const currentQuestion = quizData.quiz[currentIndex];

  const handleOptionClick = (option) => {
    if (isAnswered) return; // prevent multiple answers
    setSelectedOption(option);
    setIsAnswered(true);

    if (option === currentQuestion.answer) {
      setScore((prev) => prev + 1);
    }
  };

  const handleNext = () => {
    if (currentIndex + 1 < quizData.quiz.length) {
      setCurrentIndex((prev) => prev + 1);
      setSelectedOption(null);
      setIsAnswered(false);
    } else {
      setShowResults(true);
    }
  };

  return (
    <div className="max-w-xl mx-auto bg-white shadow-md rounded-2xl p-6 mt-6">
      <h2 className="text-2xl font-bold text-center mb-4 text-indigo-600">
        {quizData.title || "Generated Quiz"}
      </h2>

      {!showResults ? (
        <>
          <div>
            <h3 className="text-lg font-semibold mb-4">
              Q{currentIndex + 1}. {currentQuestion.question}
            </h3>

            <div className="space-y-3">
              {currentQuestion.options.map((option, idx) => {
                const isCorrect = option === currentQuestion.answer;
                const isSelected = option === selectedOption;

                return (
                  <button
                    key={idx}
                    onClick={() => handleOptionClick(option)}
                    className={`w-full text-left px-4 py-2 border rounded-lg transition ${
                      isAnswered
                        ? isCorrect
                          ? "bg-green-100 border-green-500"
                          : isSelected
                          ? "bg-red-100 border-red-500"
                          : "bg-gray-50"
                        : "hover:bg-blue-50 border-gray-300"
                    }`}
                  >
                    {option}
                  </button>
                );
              })}
            </div>

            {isAnswered && (
              <div className="mt-4 text-sm">
                {selectedOption === currentQuestion.answer ? (
                  <p className="text-green-600 font-medium">✅ Correct!</p>
                ) : (
                  <p className="text-red-600 font-medium">❌ Incorrect!</p>
                )}
                <p className="mt-1 text-gray-600 italic">
                  Explanation: {currentQuestion.explanation}
                </p>
              </div>
            )}

            <div className="mt-6 text-right">
              {isAnswered && (
                <button
                  onClick={handleNext}
                  className="bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700 transition"
                >
                  {currentIndex + 1 === quizData.quiz.length
                    ? "Finish Quiz"
                    : "Next Question →"}
                </button>
              )}
            </div>
          </div>

          <div className="mt-4 text-sm text-gray-500 text-center">
            Question {currentIndex + 1} of {quizData.quiz.length}
          </div>
        </>
      ) : (
        <div className="text-center">
          <h3 className="text-xl font-semibold text-gray-700">
            🎉 Quiz Complete!
          </h3>
          <p className="mt-2 text-lg text-indigo-600 font-bold">
            Your Score: {score} / {quizData.quiz.length}
          </p>
        </div>
      )}
    </div>
  );
};

export default QuizDisplay;
