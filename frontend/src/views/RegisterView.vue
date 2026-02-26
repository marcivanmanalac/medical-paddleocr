<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../stores/auth'

const router = useRouter()

const username = ref('')
const password = ref('')
const fullName = ref('')
const email = ref('')
const role = ref('patient')
const errorMsg = ref('')
const isLoading = ref(false)

const handleRegister = async () => {
  if (!username.value || !password.value || !fullName.value) {
    errorMsg.value = 'Please fill out all required fields'
    return
  }
  
  isLoading.value = true
  errorMsg.value = ''
  
  try {
    await api.post('/register', {
      username: username.value,
      password: password.value,
      full_name: fullName.value,
      email: email.value || null,
      role: role.value
    })
    
    // Successful registration, redirect to login
    router.push('/login?registered=true')
  } catch (err) {
    errorMsg.value = err.response?.data?.detail || 'Registration failed. Please try again.'
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-50 to-slate-200 py-12 px-4 sm:px-6 lg:px-8">
    <div class="max-w-md w-full space-y-8 bg-white p-10 rounded-2xl shadow-xl ring-1 ring-slate-900/5">
      <div class="text-center">
        <h2 class="mt-6 text-3xl font-bold tracking-tight text-slate-900">Create an Account</h2>
        <p class="mt-2 text-sm text-slate-600">Register to use the Medical Data system</p>
      </div>
      
      <form class="mt-8 space-y-6" @submit.prevent="handleRegister">
        <div class="space-y-4">
          <div>
            <label for="username" class="block text-sm font-medium text-slate-700">Username *</label>
            <input id="username" v-model="username" type="text" required class="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm px-3 py-2 border ring-1 ring-inset ring-slate-300">
          </div>
          <div>
            <label for="fullName" class="block text-sm font-medium text-slate-700">Full Name *</label>
            <input id="fullName" v-model="fullName" type="text" required class="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm px-3 py-2 border ring-1 ring-inset ring-slate-300">
          </div>
          <div>
            <label for="email" class="block text-sm font-medium text-slate-700">Email Address (Optional)</label>
            <input id="email" v-model="email" type="email" class="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm px-3 py-2 border ring-1 ring-inset ring-slate-300">
          </div>
          <div>
            <label for="role" class="block text-sm font-medium text-slate-700">Account Type *</label>
            <select id="role" v-model="role" class="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm px-3 py-2 border ring-1 ring-inset ring-slate-300">
              <option value="patient">Patient</option>
              <option value="doctor">Doctor</option>
              <option value="nurse">Nurse</option>
            </select>
          </div>
          <div>
            <label for="password" class="block text-sm font-medium text-slate-700">Password *</label>
            <input id="password" v-model="password" type="password" required class="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm px-3 py-2 border ring-1 ring-inset ring-slate-300">
          </div>
        </div>

        <div v-if="errorMsg" class="rounded-md bg-red-50 p-4">
          <div class="flex">
            <div class="ml-3">
              <h3 class="text-sm font-medium text-red-800">{{ errorMsg }}</h3>
            </div>
          </div>
        </div>

        <div>
           <button type="submit" :disabled="isLoading" class="group relative flex w-full justify-center rounded-md bg-primary-600 px-3 py-2.5 text-sm font-semibold text-white hover:bg-primary-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary-600 transition-colors duration-200 disabled:opacity-70">
            {{ isLoading ? 'Creating account...' : 'Create Account' }}
          </button>
        </div>
      </form>
      <div class="mt-4 text-center">
        <p class="text-sm text-slate-600">
          Already have an account? 
          <router-link to="/login" class="font-medium text-primary-600 hover:text-primary-500">Sign in here</router-link>
        </p>
      </div>
    </div>
  </div>
</template>
