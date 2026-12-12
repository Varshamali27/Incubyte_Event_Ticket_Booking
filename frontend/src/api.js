
const API_BASE_URL = 'http://127.0.0.1:8000/api'

export async function apiRequest(endpoint, options = {}) {
  const token = localStorage.getItem('accessToken')

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token && {
        Authorization: `Bearer ${token}`,
      }),
      ...options.headers,
    },
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(
      data.detail || data.message || JSON.stringify(data)
    )
  }

  return data
}
