import { FormEvent, useState } from 'react'

interface LivingDetailsProps {
  placeholder?: string
  onSearch: (query: string, responseData: unknown) => void
}

const API_URL = 'https://7yx8upfbp4.execute-api.eu-north-1.amazonaws.com/testing'

const EIRCODE_PATTERN = /^[AC-FHKNPRTV-Y][0-9][0-9AC-FHKNPRTV-Y] ?[0-9AC-FHKNPRTV-Y]{4}$/i

function isValidSearchQuery(value: string) {
  const query = value.trim()
  return EIRCODE_PATTERN.test(query)
}

function LivingDetails({ placeholder = 'Enter an Eircode', onSearch }: LivingDetailsProps) {
  const [query, setQuery] = useState('')
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const trimmedQuery = query.trim()

    if (!isValidSearchQuery(trimmedQuery)) {
      setError('Enter a valid Irish Eircode.')
      return
    }

    setError('')
    setIsSubmitting(true)

    try {
      const response = await fetch(API_URL + '/dev', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ eircode: trimmedQuery }),
      })

      if (!response.ok) {
        throw new Error(`The server returned HTTP ${response.status}.`)
      }

      const responseData: unknown = await response.json()
      console.log(responseData)
      onSearch(trimmedQuery, responseData)
    } catch (requestError) {
      const message =
        requestError instanceof Error
          ? requestError.message
          : 'Could not reach the server. Please try again.'
      setError(message)
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <form className="search-bar" role="search" onSubmit={handleSubmit}>
      <label htmlFor="eircode">Eircode:</label>
      <input
        id="eircode"
        type="search"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder={placeholder}
        aria-invalid={Boolean(error)}
        aria-describedby={error ? 'eircode-error' : undefined}
      />
      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? 'Searching...' : 'Search'}
      </button>
      {error && (
        <p id="eircode-error" role="alert">
          {error}
        </p>
      )}
    </form>
  )
}

export default LivingDetails
