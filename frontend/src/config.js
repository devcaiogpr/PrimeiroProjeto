// URL base da API. Vem de VITE_API_URL (.env / .env.local); se ausente ou vazia, usa o padrão.
// Barras no final são removidas para que `${API_URL}/usuarios` não vire "//usuarios".
export const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/+$/, '')
