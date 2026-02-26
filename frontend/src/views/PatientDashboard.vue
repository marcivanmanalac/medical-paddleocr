<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore, api } from '../stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const documents = ref([])

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}

const fetchDocuments = async () => {
  try {
    const response = await api.get(`/documents?patient_username=${authStore.user.username}`)
    documents.value = response.data
  } catch (error) {
    console.error('Failed to fetch documents', error)
  }
}

onMounted(() => {
  fetchDocuments()
})
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <nav class="bg-white shadow-sm border-b border-slate-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between h-16">
          <div class="flex items-center">
            <h1 class="text-xl font-bold text-primary-600">Patient Portal</h1>
          </div>
          <div class="flex items-center space-x-4">
            <span class="text-sm text-slate-600 font-medium">Hello, {{ authStore.user?.full_name }}</span>
            <button @click="handleLogout" class="rounded bg-slate-100 px-3 py-1.5 text-sm font-semibold text-slate-900 shadow-sm hover:bg-slate-200 transition-colors">
              Log out
            </button>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto py-10 sm:px-6 lg:px-8 space-y-8">
      
      <section class="bg-white shadow sm:rounded-lg overflow-hidden">
        <div class="px-4 py-5 sm:px-6 border-b border-slate-200 bg-slate-50">
          <h3 class="text-lg leading-6 font-medium text-slate-900">My Medical Records</h3>
          <p class="mt-1 max-w-2xl text-sm text-slate-500">View documents uploaded to your file.</p>
        </div>
        <ul role="list" class="divide-y divide-slate-200">
          <li v-if="documents.length === 0" class="px-4 py-8 text-center text-sm text-slate-500">
            No documents found in your record.
          </li>
          <li v-for="doc in documents" :key="doc.id" class="px-4 py-4 sm:px-6 hover:bg-slate-50 transition-colors">
            <div class="flex items-center justify-between">
              <p class="text-sm font-medium text-primary-600 truncate">
                {{ doc.filename }}
              </p>
            </div>
            <div class="mt-2 sm:flex sm:justify-between">
              <div class="sm:flex">
                <p class="flex items-center text-sm text-slate-500">
                  Uploaded by: {{ doc.uploaded_by }}
                </p>
              </div>
              <div class="mt-2 flex items-center text-sm text-slate-500 sm:mt-0">
                 Date: {{ new Date(doc.upload_date).toLocaleDateString() }}
              </div>
            </div>
            <!-- Show document if completed -->
            <div v-if="doc.status === 'completed'" class="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
              <div class="bg-white p-4 rounded-md border border-slate-200 shadow-sm flex flex-col items-center justify-center">
                 <h4 class="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2 w-full text-left">Original Document</h4>
                 <a :href="api.defaults.baseURL + '/uploads/' + doc.filename" target="_blank" class="block w-full h-full min-h-[150px] relative overflow-hidden rounded border border-slate-200 hover:border-primary-400 transition-colors">
                    <img :src="api.defaults.baseURL + '/uploads/' + doc.filename" :alt="doc.filename" class="w-full object-contain max-h-[400px]" @error="(e) => e.target.style.display='none'" />
                 </a>
              </div>
              <div class="bg-white p-4 rounded-md border border-slate-200 shadow-sm">
                <h4 class="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Document Contents</h4>
                <p class="text-sm text-slate-700 whitespace-pre-wrap font-sans max-h-[400px] overflow-y-auto">{{ doc.extracted_text || 'No text extracted.' }}</p>
              </div>
            </div>
            <div v-else class="mt-4 flex items-center text-sm text-amber-600">
              <svg class="mr-2 h-5 w-5" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
                <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
              </svg>
              Document is still processing...
            </div>
          </li>
        </ul>
      </section>

    </main>
  </div>
</template>
