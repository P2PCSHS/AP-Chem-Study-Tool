import { useEffect, useState } from 'react'

type Status = 'loading' | 'ok' | 'error'
type QuestionTopic = 'stoichiometry' | 'balancing' | 'molarity' | 'thermal_equilibrium'

// Add a new topic by adding one entry here (and the matching
// QuestionTopic type above plus the backend question generator).
const TOPICS: { value: QuestionTopic; label: string }[] = [
  { value: 'stoichiometry', label: 'Stoichiometry' },
  { value: 'balancing', label: 'Balancing' },
  { value: 'molarity', label: 'Molarity' },
  { value: 'thermal_equilibrium', label: 'Thermal Equilibrium' },
]

const formatQuestionForDisplay = (question: string, topic: QuestionTopic) => {
  if (topic !== 'stoichiometry') {
    return question
  }

  const reactionMarker = 'The reaction is: '
  const reactionStart = question.lastIndexOf(reactionMarker)
  if (reactionStart === -1) {
    return question
  }

  const equationStart = reactionStart + reactionMarker.length
  const displayedEquation = question
    .slice(equationStart)
    .replace(/(^|[+>]\s*)\d+(?=[A-Z(])/g, '$1#')
  return `${question.slice(0, equationStart)}${displayedEquation}`
}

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
          setQuestion(formatQuestionForDisplay(data.question, questionTopic))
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

    if (questionTopic === 'thermal_equilibrium' && !validateAnswer(questionTopic, answer)) {
      setResult('Enter the final temperature as a number in °C.')
      return
    }

    fetch('/api/check-answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: questionId, answer: answer.trim() }), // Include the question ID
    })
      .then(async (response) => {
        let data: {
          result?: string
          error?: string
          correct_answer?: unknown
        }
        try {
          data = await response.json()
        } catch {
          setResult(
            `Error checking answer: server returned invalid data (HTTP ${response.status}).`,
          )
          return
        }

        if (data.error) {
          setResult(`Error checking answer: ${data.error}`)
          return
        }

        if (data.result === 'correct') {
          setAnswer('')
          setResult('Correct!')
          fetch(`/api/question/${questionTopic}`)
            .then(async (nextResponse) => {
              let nextQuestion: {
                id?: string
                question?: string
                error?: string
              }
              try {
                nextQuestion = await nextResponse.json()
              } catch {
                setResult(
                  `Correct, but the next question response was invalid (HTTP ${nextResponse.status}).`,
                )
                return
              }

              if (nextQuestion.error) {
                setResult(`Correct, but could not load the next question: ${nextQuestion.error}`)
              } else if (
                !nextResponse.ok ||
                typeof nextQuestion.id !== 'string' ||
                typeof nextQuestion.question !== 'string'
              ) {
                setResult(
                  `Correct, but could not load the next question (HTTP ${nextResponse.status}).`,
                )
              } else {
                setQuestion(formatQuestionForDisplay(nextQuestion.question, questionTopic))
                setQuestionId(nextQuestion.id)
                setResult('Correct! Here is your next question.')
              }
            })
            .catch(() => setResult('Correct, but could not load the next question.'))
        } else if (data.result === 'incorrect') {
          setResult(`Incorrect. The correct answer is: ${JSON.stringify(data.correct_answer)}`)
        } else {
          setResult(`Error checking answer: unexpected response (HTTP ${response.status}).`)
        }
      })
      .catch(() => setResult('Error checking answer: could not reach the server.'))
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
          <h3 className="question_type">Stoichiometry</h3>
          <p>
            <span className="bold">Format:</span> Limiting reagent, moles of the first product
            formed when the limiting reagent fully reacts.
          </p>
          <p>
            <span className="bold">Example question:</span> 3 moles of H2 and 6 moles of O2; 2H2 +
            O2 -&gt; 2H2O
          </p>
          <p>
            <span className="bold">Answer to enter:</span> H2, 3
          </p>
          <p>Here 3 is the amount of the first product (H2O) in moles.</p>
          <p className="bold">Other Notes:</p>
          <ul>
            <li>Ensure there is a comma between the limiting reagent and moles produced</li>
            <li>Capitalization and spaces are not considered.</li>
          </ul>
          <h3 className="question_type">Balancing</h3>
          <p>
            Enter the fully balanced equation include coefficients and using -&gt; between reactants
            and products.
          </p>
          <p>
            <span className="bold">Example question:</span> H2 + O2 -&gt; H2O
          </p>
          <p>
            <span className="bold">Answer to enter:</span> 2H2 + O2 -&gt; 2H2O
          </p>
          <p>Spaces are optional and a coefficient of 1 isn't necessary.</p>
          <h3 className="question_type">Molarity</h3>
          <p>Enter the numeric molarity only.</p>
          <p>
            <span className="bold">Example question:</span> What is the molarity of 0.5 moles of
            NaCl in 2 liters of solution?
          </p>
          <p>
            <span className="bold">Answer to enter:</span> 0.25
          </p>
          <h3 className="question_type">Thermal Equilibrium</h3>
          <p>
            Enter the final equilibrium temperature of both substances in °C, rounded to the nearest
            whole degree.
          </p>
          <p>
            <span className="bold">Example question:</span> A 50 g sample of Aluminum at 100 °C
            (specific heat 0.897 J/(g·°C)) is placed in 100 g of water at 20 °C. Assuming no heat
            is lost to the surroundings, what is the final temperature of both the metal and the
            water?
          </p>
          <p>
            <span className="bold">Example answer:</span> 28
          </p>
        </main>
      </div>
    </div>
  )
}

// idk what validate answer is doing at this point since come of its functionality is for
const validateAnswer = (topic: QuestionTopic, answer: string): boolean => {
  if (topic === 'stoichiometry') {
    try {
      const parsed = JSON.parse(answer)
      return (
        typeof parsed.limiting_reagent === 'string' &&
        typeof parsed.products === 'object' &&
        Object.values(parsed.products).every((value) => typeof value === 'number')
      )
    } catch {
      return false
    }
  } else if (topic === 'balancing') {
    return /^[A-Za-z0-9\s+>-]+$/.test(answer.trim()) // Simple regex for chemical equations
  } else if (topic === 'molarity') {
    return !isNaN(parseFloat(answer.trim())) // Check if it's a valid number
  } else if (topic === 'thermal_equilibrium') {
    return answer.trim() !== '' && Number.isFinite(Number(answer))
  }
  return false
}

export default App
