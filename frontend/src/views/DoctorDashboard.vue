<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore, api } from '../stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const documents = ref([])
const newPatientUsername = ref('')
const selectedFile = ref(null)
const uploadStatus = ref('')
const isUploading = ref(false)

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}

const fetchDocuments = async () => {
  try {
    const response = await api.get('/documents')
    documents.value = response.data
  } catch (error) {
    console.error('Failed to fetch documents', error)
  }
}

const handleFileSelect = (event) => {
  selectedFile.value = event.target.files[0]
}

const handleUpload = async () => {
  if (!selectedFile.value || !newPatientUsername.value) {
    uploadStatus.value = 'Please select a file and enter a patient username.'
    return
  }

  isUploading.value = true
  uploadStatus.value = 'Uploading and processing...'
  
  const formData = new FormData()
  formData.append('file', selectedFile.value)
  formData.append('patient_username', newPatientUsername.value)

  try {
    await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    uploadStatus.value = 'Upload successful!'
    selectedFile.value = null
    newPatientUsername.value = ''
    document.getElementById('file-upload').value = ''
    await fetchDocuments() // Refresh list
  } catch (error) {
    console.error(error)
    uploadStatus.value = error.response?.data?.detail || 'Upload failed.'
  } finally {
    isUploading.value = false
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
            <h1 class="text-xl font-bold text-primary-600">Medical Staff Dashboard</h1>
          </div>
          <div class="flex items-center space-x-4">
            <span class="text-sm text-slate-600 font-medium">Logged in as: {{ authStore.user?.full_name }} ({{ authStore.user?.role }})</span>
            <button @click="handleLogout" class="rounded bg-slate-100 px-3 py-1.5 text-sm font-semibold text-slate-900 shadow-sm hover:bg-slate-200 transition-colors">
              Log out
            </button>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto py-10 sm:px-6 lg:px-8 space-y-8">
      
      <!-- Upload Section -->
      <section class="bg-white shadow sm:rounded-lg overflow-hidden">
        <div class="px-4 py-5 sm:px-6 border-b border-slate-200 bg-slate-50">
          <h3 class="text-lg leading-6 font-medium text-slate-900">Upload Medical Document</h3>
          <p class="mt-1 max-w-2xl text-sm text-slate-500">Upload a document image to process via OCR.</p>
        </div>
        <div class="px-4 py-5 sm:p-6">
          <form @submit.prevent="handleUpload" class="space-y-4 max-w-xl">
            <div>
              <label for="patient" class="block text-sm font-medium text-slate-700">Patient Username</label>
              <input type="text" id="patient" v-model="newPatientUsername" required class="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm px-3 py-2 border">
            </div>
            <div>
              <label for="file-upload" class="block text-sm font-medium text-slate-700">Document Image</label>
              <input type="file" id="file-upload" @change="handleFileSelect" accept="image/*" capture="environment" required class="mt-1 block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-primary-50 file:text-primary-700 hover:file:bg-primary-100">
            </div>
            <button type="submit" :disabled="isUploading" class="inline-flex justify-center rounded-md border border-transparent bg-primary-600 py-2 px-4 text-sm font-medium text-white shadow-sm hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 disabled:opacity-50">
              {{ isUploading ? 'Processing...' : 'Upload and Extract Text' }}
            </button>
            <p v-if="uploadStatus" :class="{'text-green-600': uploadStatus.includes('success'), 'text-red-600': !uploadStatus.includes('success') && !uploadStatus.includes('Processing')}" class="text-sm mt-2">
              {{ uploadStatus }}
            </p>
          </form>
        </div>
      </section>

      <!-- OCR Results Section -->
      <section class="bg-white shadow sm:rounded-lg overflow-hidden">
        <div class="px-4 py-5 sm:px-6 border-b border-slate-200 bg-slate-50">
          <h3 class="text-lg leading-6 font-medium text-slate-900">Recent Documents</h3>
        </div>
        <ul role="list" class="divide-y divide-slate-200">
          <li v-if="documents.length === 0" class="px-4 py-8 text-center text-sm text-slate-500">
            No documents found.
          </li>
          <li v-for="doc in documents" :key="doc.id" class="px-4 py-4 sm:px-6">
            <div class="flex items-center justify-between">
              <p class="text-sm font-medium text-primary-600 truncate">
                {{ doc.filename }}
              </p>
              <div class="ml-2 flex flex-shrink-0">
                <p class="inline-flex rounded-full bg-green-100 px-2 text-xs font-semibold leading-5 text-green-800">
                  {{ doc.status }}
                </p>
              </div>
            </div>
            <div class="mt-2 sm:flex sm:justify-between">
              <div class="sm:flex">
                <p class="flex items-center text-sm text-slate-500">
                  Patient: {{ doc.patient_username }}
                </p>
              </div>
              <div class="mt-2 flex items-center text-sm text-slate-500 sm:mt-0">
                 Uploaded at: {{ new Date(doc.upload_date).toLocaleString() }}
              </div>
            </div>
            <div class="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
              <!-- Render Original Image (if available) -->
              <div v-if="doc.filename" class="bg-slate-50 p-4 rounded-md border border-slate-200 flex flex-col items-center justify-center">
                <h4 class="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2 w-full text-left">Original Document</h4>
                <a :href="api.defaults.baseURL + '/uploads/' + doc.filename" target="_blank" class="block w-full h-full min-h-[150px] relative overflow-hidden rounded border border-slate-200 hover:border-primary-400 transition-colors">
                  <img :src="api.defaults.baseURL + '/uploads/' + doc.filename" :alt="doc.filename" class="w-full object-contain max-h-[400px]" @error="(e) => e.target.style.display='none'" />
                </a>
              </div>
              
              <!-- Render Extracted Text -->
              <div class="bg-slate-50 p-4 rounded-md border border-slate-200">
                <h4 class="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Extracted Text</h4>
                <pre class="text-sm text-slate-700 whitespace-pre-wrap font-sans max-h-[400px] overflow-y-auto">{{ doc.extracted_text || 'No text extracted.' }}</pre>
              </div>
            </div>
          </li>
        </ul>
      </section>

    </main>
  </div>
</template>
