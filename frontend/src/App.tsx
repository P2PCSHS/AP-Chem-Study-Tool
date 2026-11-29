import { useEffect, useState } from 'react'

type Status = 'loading' | 'ok' | 'error'
type QuestionTopic = 'stoichiometry' | 'balancing' | 'molarity'

function App() {
  const [message, setMessage] = useState('')
  const [status, setStatus] = useState<Status>('loading')
  const [questionTopic, setQuestionTopic] = useState<QuestionTopic>('stoichiometry')
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [result, setResult] = useState<string | null>(null)

  useEffect(() => {
    fetch('/api/hello')
      .then((response) => response.json())
      .then((data) => {
        setMessage(data.message)
        setStatus('ok')
      })
      .catch(() => setStatus('error'))
  }, [])

  const [currentQuestion, setCurrentQuestion] = useState<any>(null) // Store the current question details

  const fetchQuestion = () => {
    fetch(`/api/question/${questionTopic}`)
      .then((response) => response.json())
      .then((data) => {
        if (data.error) {
          setQuestion('Error fetching question.')
        } else {
          setQuestion(data.question)
          setCurrentQuestion(data) // Store the full question details
          setResult(null) // Clear the result for the new question
          setAnswer('') // Clear the answer input
        }
      })
      .catch(() => setQuestion('Error fetching question.'))
  }

  useEffect(() => {
    fetchQuestion()
  }, [questionTopic])

  const handleAnswerChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setAnswer(e.target.value)
  }

  const handleQuestionTopicChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setQuestionTopic(e.target.value as QuestionTopic)
  }

  const handleSubmit = () => {
    fetch('/api/check-answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topic: questionTopic, answer, question: currentQuestion }),
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.result === 'correct') {
          setResult('Correct! Generating a new question...')
          setTimeout(fetchQuestion, 2000) // Generate a new question after 2 seconds
        } else if (data.result === 'incorrect') {
          setResult(`Incorrect. The correct answer is: ${data.correct_answer}`)
        } else {
          setResult('Error checking answer.')
        }
      })
      .catch(() => setResult('Error checking answer.'))
  }

  return (
    <main>
      <h1>AP Chem Study Tool</h1>
      <p>
        Backend says: {status === 'loading' && <em>loading…</em>}
        {status === 'ok' && <strong>{message}</strong>}
        {status === 'error' && (
          <span className="error">could not reach the backend. Is Flask running?</span>
        )}
      </p>
      <div>
        <label htmlFor="questionTopic">Select Question Topic: </label>
        <select id="questionTopic" value={questionTopic} onChange={handleQuestionTopicChange}>
          <option value="stoichiometry">Stoichiometry</option>
          <option value="balancing">Balancing</option>
          <option value="molarity">Molarity</option>
        </select>
      </div>
      <div>
        <p><strong>Question:</strong> {question}</p>
        {questionTopic === 'stoichiometry' && (
          <p><em>Enter the balanced equation with hashtags (e.g., #2H2 + #O2 -&gt; #2H2O) and the moles of product.</em></p>
        )}
        {questionTopic === 'balancing' && (
          <p><em>Enter the balanced equation (e.g., 2H2 + O2 -&gt; 2H2O).</em></p>
        )}
        {questionTopic === 'molarity' && (
          <p><em>Enter the molarity (e.g., 2.5).</em></p>
        )}
      </div>
      <div>
        <label htmlFor="answer">Enter your answer: </label>
        <input
          id="answer"
          type="text"
          value={answer}
          onChange={handleAnswerChange}
          placeholder="Type your answer here"
        />
      </div>
      <button onClick={handleSubmit}>Submit</button>
      {result && <p><strong>Result:</strong> {result}</p>}
    </main>
  )
}

export default App