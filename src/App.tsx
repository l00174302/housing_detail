import { useState } from 'react'
import SearchBar from './components/SearchBar'
import './App.css'

function App() {
  const [submittedSearch, setSubmittedSearch] = useState('')

  return (
    <main className="app">
      <section className="search-panel">
        <SearchBar
          placeholder="Enter Eircode or address..."
          onSearch={setSubmittedSearch}
        />
        {submittedSearch && (
          <p className="search-result" aria-live="polite">
            Searching for <strong>{submittedSearch}</strong>
          </p>
        )}
      </section>
    </main>
  )
}

export default App
