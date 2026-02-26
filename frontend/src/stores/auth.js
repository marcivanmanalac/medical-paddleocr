import { defineStore } from 'pinia'
import axios from 'axios'

const API_PORT = import.meta.env.VITE_API_PORT || 8000;
// Dynamically get the hostname so it works when accessed from other devices on the LAN
const baseURL = `http://${window.location.hostname}:${API_PORT}`;

const api = axios.create({
  baseURL: baseURL,
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: JSON.parse(localStorage.getItem('user')) || null,
    token: localStorage.getItem('token') || null,
    error: null,
    loading: false
  }),
  
  getters: {
    isAuthenticated: (state) => !!state.token && !!state.user
  },
  
  actions: {
    async login(username, password) {
      this.loading = true
      this.error = null
      try {
        const formData = new URLSearchParams()
        formData.append('username', username)
        formData.append('password', password)
        
        const response = await api.post('/token', formData)
        this.token = response.data.access_token
        localStorage.setItem('token', this.token)
        
        // Fetch user profile
        const userResp = await api.get('/users/me')
        this.user = userResp.data
        localStorage.setItem('user', JSON.stringify(this.user))
        
        return true
      } catch (err) {
        this.error = err.response?.data?.detail || 'Login failed'
        return false
      } finally {
        this.loading = false
      }
    },
    
    logout() {
      this.user = null
      this.token = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
  }
})

export { api }
