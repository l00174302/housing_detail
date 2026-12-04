import { FormEvent, useState } from 'react'

interface SearchBarProps {
  placeholder?: string
  onSearch: (query: string) => void
}

function SearchBar({ placeholder = 'Search for housing...', onSearch }: SearchBarProps) {
  const [query, setQuery] = useState('')

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    onSearch(query.trim())
  }

  return (
    <form className="search-bar" role="search" onSubmit={handleSubmit}>
      <svg
        className="search-bar__icon"
        viewBox="0 0 24 24"
        fill="none"
        aria-hidden="true"
      >
        <circle cx="11" cy="11" r="6" stroke="currentColor" strokeWidth="2" />
        <path d="M16 16l4 4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      </svg>
      <input
        type="search"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder={placeholder}
        aria-label="Search housing"
      />
      <button type="submit">Search</button>
    </form>
  )
}

export default SearchBar
