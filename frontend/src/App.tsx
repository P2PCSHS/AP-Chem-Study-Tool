import { useEffect, useState } from 'react'

type Status = 'loading' | 'ok' | 'error'
type QuestionTopic = 'stoichiometry' | 'balancing' | 'molarity'

// Add a new topic by adding one entry here (and the matching
// QuestionTopic type above plus the backend question generator).
const TOPICS: { value: QuestionTopic; label: string }[] = [
  { value: 'stoichiometry', label: 'Stoichiometry' },
  { value: 'balancing', label: 'Balancing' },
  { value: 'molarity', label: 'Molarity' },
]

function App() {
  const [message, setMessage] = useState('')
  const [status, setStatus] = useState<Status>('loading')
  const [questionTopic, setQuestionTopic] = useState<QuestionTopic>('stoichiometry')
  const [question, setQuestion] = useState('')
  const [questionId, setQuestionId] = useState<string | null>(null) // Store the question ID
  const [answer, setAnswer] = useState('')
  const [result, setResult] = useState<string | null>(null)

  // Fetch the backend's hello message on load
  useEffect(() => {
    fetch('/api/hello')
      .then((response) => response.json())
      .then((data) => {
        setMessage(data.message)
        setStatus('ok')
      })
      .catch(() => setStatus('error'))
  }, [])

  // Fetch the question when the topic changes
  useEffect(() => {
    fetch(`/api/question/${questionTopic}`)
      .then((response) => response.json())
      .then((data) => {
        if (data.error) {
          setQuestion('Error fetching question.')
        } else {
          setQuestion(data.question)
          setQuestionId(data.id) // Store the question ID
        }
      })
      .catch(() => setQuestion('Error fetching question.'))
  }, [questionTopic])

  const handleAnswerChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setAnswer(e.target.value)
  }

  const handleQuestionTopicChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setQuestionTopic(e.target.value as QuestionTopic)
    setAnswer('') // Reset the answer when the topic changes
    setResult(null) // Clear the result when the topic changes
  }

  const handleSubmit = () => {
    if (!questionId) {
      setResult('Error: No question ID found.')
      return
    }

    fetch('/api/check-answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: questionId, answer: answer.trim() }), // Include the question ID
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.result === 'correct') {
          setResult('Correct!')
        } else if (data.result === 'incorrect') {
          setResult(`Incorrect. The correct answer is: ${JSON.stringify(data.correct_answer)}`)
        } else {
          setResult('Error checking answer.')
        }
      })
      .catch(() => setResult('Error checking answer.'))
  }

  return (
    <div className="page">
      <header className="topbar">
        <div className="topbar-title">AP Chem Study Tool</div>
      </header>

      <div className="content">
        <main className="card">
          <h1>AP Chem Study Tool</h1>
          <p className="backend-status">
            Backend says: {status === 'loading' && <em>loading…</em>}
            {status === 'ok' && <strong>{message}</strong>}
            {status === 'error' && (
              <span className="error">could not reach the backend. Is Flask running?</span>
            )}
          </p>

          <div>
            <label className="field-label" htmlFor="questionTopic">
              Select Question Topic
            </label>
            <select
              id="questionTopic"
              className="topic-select"
              value={questionTopic}
              onChange={handleQuestionTopicChange}
            >
              {TOPICS.map((topic) => (
                <option key={topic.value} value={topic.value}>
                  {topic.label}
                </option>
              ))}
            </select>
          </div>

          <div className="question-box">
            <div className="field-label">
              <strong>Question</strong>
            </div>
            <p className="question-text">{question}</p>
          </div>

          <div>
            <label className="field-label" htmlFor="answer">
              Enter your answer
            </label>
            <div className="answer-row">
              <input
                id="answer"
                type="text"
                value={answer}
                onChange={handleAnswerChange}
                placeholder="Type your answer here"
              />
              <button className="submit-button" onClick={handleSubmit}>
                Submit →
              </button>
            </div>
          </div>
          {result && (
            <p className="result">
              <strong>Result:</strong> {result}
            </p>
          )}
        </main>
      </div>
      <div className="content">
            <main className="card format_guide">
              <h1 className="center">Answer Format Guide</h1>
              <h3 className = "question_type">Stoichiometry</h3>
              <p><span className="bold">Format:</span> Answers should be in the format: Limiting Reagent, # of moles of first product created.</p>
              <p><span className = "bold">Example question:</span> 3 moles of H2 and 6 moles of O2</p>
              <p><span className = "bold">Answer:</span> H2, 3</p>
              <p className = "bold">Other Notes:</p>
              <ul>
                <li>Ensure there is a comma between the limiting reagent and moles produced</li>
                <li>Capitalization and Spaces are not considered.</li>
              </ul>
            </main>
      </div>
    </div>
  )
}

const validateAnswer = (topic: QuestionTopic, answer: string): boolean => {
  if (topic === 'stoichiometry') {
    try {
      const parsed = JSON.parse(answer);
      return (
        typeof parsed.limiting_reagent === 'string' &&
        typeof parsed.products === 'object' &&
        Object.values(parsed.products).every((value) => typeof value === 'number')
      );
    } catch {
      return false;
    }
  } else if (topic === 'balancing') {
    return /^[A-Za-z0-9\s\+\->]+$/.test(answer.trim()); // Simple regex for chemical equations
  } else if (topic === 'molarity') {
    return !isNaN(parseFloat(answer.trim())); // Check if it's a valid number
  }
  return false;
};

export default App