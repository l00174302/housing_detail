import { useState } from 'react'
import LivingDetails from './components/LivingDetails'

function App() {
  const [submittedSearch, setSubmittedSearch] = useState('')
  const [responseData, setResponseData] = useState<unknown>(null)

  const handleSearch = (query: string, data: unknown) => {
    setSubmittedSearch(query)
    setResponseData(data)
  }

  return (
    <main className="app">
      <section className="search-panel">
        <LivingDetails onSearch={handleSearch} />
        {submittedSearch && (
          <section aria-live="polite">
            <p>
              Searched for <strong>{submittedSearch}</strong>
            </p>
            <pre>{JSON.stringify(responseData, null, 2)}</pre>
          </section>
        )}
      </section>
    </main>
  )
}

export default App
