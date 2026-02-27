<script setup>
import { ref, computed, onMounted } from "vue";
import { useAuthStore, api } from "../stores/auth";
import { useRouter } from "vue-router";

const authStore = useAuthStore();
const router = useRouter();

const documents = ref([]);
const newPatientUsername = ref("");
const selectedFile = ref(null);
const uploadStatus = ref("");
const isUploading = ref(false);
const imagePreviewUrl = ref(null);
const uploadProgress = ref(0);
const processingStage = ref("idle"); // 'idle', 'uploading', 'extracting'
const fullscreenImageUrl = ref(null);

const searchQuery = ref("");
const filterStartDate = ref("");
const filterEndDate = ref("");

const filteredAndSortedDocuments = computed(() => {
  let result = documents.value;

  if (searchQuery.value) {
    const lowerQuery = searchQuery.value.toLowerCase();
    result = result.filter(
      (doc) =>
        doc.patient_username &&
        doc.patient_username.toLowerCase().includes(lowerQuery),
    );
  }

  if (filterStartDate.value) {
    const start = new Date(filterStartDate.value).getTime();
    result = result.filter(
      (doc) => new Date(doc.upload_date).getTime() >= start,
    );
  }

  if (filterEndDate.value) {
    const end = new Date(filterEndDate.value);
    end.setDate(end.getDate() + 1);
    const endTime = end.getTime();
    result = result.filter(
      (doc) => new Date(doc.upload_date).getTime() < endTime,
    );
  }

  return result.slice().sort((a, b) => {
    return new Date(b.upload_date) - new Date(a.upload_date);
  });
});

const handleLogout = () => {
  authStore.logout();
  router.push("/login");
};

const fetchDocuments = async () => {
  try {
    const response = await api.get("/documents");
    documents.value = response.data;
  } catch (error) {
    console.error("Failed to fetch documents", error);
  }
};

const handleFileSelect = (event) => {
  selectedFile.value = event.target.files[0];
  if (selectedFile.value) {
    imagePreviewUrl.value = URL.createObjectURL(selectedFile.value);
  } else {
    imagePreviewUrl.value = null;
  }
};

const triggerFullscreen = (url) => {
  fullscreenImageUrl.value = url;
};

const closeFullscreen = () => {
  fullscreenImageUrl.value = null;
};

const handleUpload = async () => {
  if (!selectedFile.value || !newPatientUsername.value) {
    uploadStatus.value = "Please select a file and enter a patient username.";
    return;
  }

  isUploading.value = true;
  uploadStatus.value = "";
  uploadProgress.value = 0;
  processingStage.value = "uploading";

  const formData = new FormData();
  formData.append("file", selectedFile.value);
  formData.append("patient_username", newPatientUsername.value);

  try {
    await api.post("/upload", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
      onUploadProgress: (progressEvent) => {
        const percentCompleted = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total,
        );
        uploadProgress.value = percentCompleted;
        if (percentCompleted === 100) {
          processingStage.value = "extracting";
        }
      },
    });
    uploadStatus.value = "Upload successful!";
    selectedFile.value = null;
    newPatientUsername.value = "";
    imagePreviewUrl.value = null;
    document.getElementById("file-upload").value = "";
    await fetchDocuments(); // Refresh list
  } catch (error) {
    console.error(error);
    uploadStatus.value = error.response?.data?.detail || "Upload failed.";
  } finally {
    isUploading.value = false;
    processingStage.value = "idle";
  }
};

onMounted(() => {
  fetchDocuments();
});
</script>

<template>
  <div class="min-h-screen bg-slate-50">
    <nav class="bg-white shadow-sm border-b border-slate-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between h-16">
          <div class="flex items-center">
            <h1 class="text-xl font-bold text-primary-600">
              Medical Staff Dashboard
            </h1>
          </div>
          <div class="flex items-center space-x-4">
            <span class="text-sm text-slate-600 font-medium"
              >Logged in as: {{ authStore.user?.full_name }} ({{
                authStore.user?.role
              }})</span
            >
            <button
              @click="handleLogout"
              class="rounded bg-slate-100 px-3 py-1.5 text-sm font-semibold text-slate-900 shadow-sm hover:bg-slate-200 transition-colors"
            >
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
          <h3 class="text-lg leading-6 font-medium text-slate-900">
            Upload Medical Document
          </h3>
          <p class="mt-1 max-w-2xl text-sm text-slate-500">
            Upload a document image to process via OCR.
          </p>
        </div>
        <div class="px-4 py-5 sm:p-6">
          <form @submit.prevent="handleUpload" class="space-y-4 max-w-xl">
            <div>
              <label
                for="patient"
                class="block text-sm font-medium text-slate-700"
                >Patient Username</label
              >
              <input
                type="text"
                id="patient"
                v-model="newPatientUsername"
                required
                class="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm px-3 py-2 border"
              />
            </div>
            <div>
              <label
                for="file-upload"
                class="block text-sm font-medium text-slate-700 mb-1"
                >Document Image</label
              >

              <!-- Image Preview -->
              <div
                v-if="imagePreviewUrl"
                class="mb-3 rounded-lg overflow-hidden border border-slate-200 bg-slate-50 relative flex justify-center py-2"
              >
                <img
                  :src="imagePreviewUrl"
                  alt="Preview"
                  class="max-h-48 object-contain"
                />
                <button
                  @click.prevent="
                    selectedFile = null;
                    imagePreviewUrl = null;
                    document.getElementById('file-upload').value = '';
                  "
                  class="absolute top-2 right-2 bg-white/80 rounded-full p-1 text-slate-600 hover:text-red-500 hover:bg-white transition-colors"
                >
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    class="h-5 w-5"
                    viewBox="0 0 20 20"
                    fill="currentColor"
                  >
                    <path
                      fill-rule="evenodd"
                      d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
                      clip-rule="evenodd"
                    />
                  </svg>
                </button>
              </div>

              <input
                type="file"
                id="file-upload"
                @change="handleFileSelect"
                accept="image/*"
                capture="environment"
                :required="!selectedFile"
                class="mt-1 block w-full text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-primary-50 file:text-primary-700 hover:file:bg-primary-100"
              />
            </div>

            <!-- Progress Section -->
            <div v-if="isUploading" class="space-y-2">
              <div class="flex justify-between text-sm font-medium">
                <span
                  :class="{
                    'text-primary-600': processingStage === 'uploading',
                    'text-slate-500': processingStage !== 'uploading',
                  }"
                >
                  Uploading Image
                </span>
                <span
                  :class="{
                    'text-primary-600': processingStage === 'extracting',
                    'text-slate-500': processingStage !== 'extracting',
                  }"
                >
                  Extracting Text
                </span>
              </div>
              <div
                class="w-full bg-slate-200 rounded-full h-2.5 overflow-hidden"
              >
                <div
                  v-if="processingStage === 'uploading'"
                  class="bg-primary-600 h-2.5 rounded-full transition-all duration-300"
                  :style="{ width: uploadProgress + '%' }"
                ></div>
                <!-- Indeterminate progress for extraction -->
                <div
                  v-else-if="processingStage === 'extracting'"
                  class="bg-primary-500 h-2.5 rounded-full w-full animate-pulse flex"
                >
                  <div
                    class="w-full h-full bg-[linear-gradient(45deg,transparent_25%,rgba(255,255,255,.15)_25%,rgba(255,255,255,.15)_50%,transparent_50%,transparent_75%,rgba(255,255,255,.15)_75%,rgba(255,255,255,.15)_100%)] bg-[length:1rem_1rem] animate-progress-stripes"
                  ></div>
                </div>
              </div>
              <p class="text-xs text-center text-slate-500 italic">
                {{
                  processingStage === "uploading"
                    ? `Uploading... ${uploadProgress}%`
                    : "Waiting for OCR processing to complete (this may take a moment)..."
                }}
              </p>
            </div>

            <button
              type="submit"
              :disabled="isUploading || !selectedFile"
              class="w-full flex justify-center rounded-md border border-transparent bg-primary-600 py-2.5 px-4 text-sm font-medium text-white shadow-sm hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <svg
                v-if="isUploading"
                class="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
                xmlns="http://www.w3.org/2000/svg"
                fill="none"
                viewBox="0 0 24 24"
              >
                <circle
                  class="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  stroke-width="4"
                ></circle>
                <path
                  class="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                ></path>
              </svg>
              {{ isUploading ? "Processing..." : "Upload and Extract Text" }}
            </button>
            <p
              v-if="uploadStatus && !isUploading"
              :class="{
                'text-green-600 bg-green-50 p-3 rounded-md border border-green-200':
                  uploadStatus.includes('success'),
                'text-red-600 bg-red-50 p-3 rounded-md border border-red-200':
                  !uploadStatus.includes('success'),
              }"
              class="text-sm mt-2 font-medium"
            >
              {{ uploadStatus }}
            </p>
          </form>
        </div>
      </section>

      <!-- OCR Results Section -->
      <section class="bg-white shadow sm:rounded-lg overflow-hidden">
        <div class="px-4 py-5 sm:px-6 border-b border-slate-200 bg-slate-50">
          <h3 class="text-lg leading-6 font-medium text-slate-900 mb-4">
            Recent Documents
          </h3>

          <!-- Filters -->
          <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label class="block text-xs font-medium text-slate-700"
                >Search Patient</label
              >
              <input
                type="text"
                v-model="searchQuery"
                placeholder="Patient username..."
                class="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm px-3 py-2 border"
              />
            </div>
            <div>
              <label class="block text-xs font-medium text-slate-700"
                >Start Date</label
              >
              <input
                type="date"
                v-model="filterStartDate"
                class="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm px-3 py-2 border"
              />
            </div>
            <div>
              <label class="block text-xs font-medium text-slate-700"
                >End Date</label
              >
              <input
                type="date"
                v-model="filterEndDate"
                class="mt-1 block w-full rounded-md border-slate-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm px-3 py-2 border"
              />
            </div>
          </div>
        </div>
        <ul role="list" class="divide-y divide-slate-200">
          <li
            v-if="filteredAndSortedDocuments.length === 0"
            class="px-4 py-8 text-center text-sm text-slate-500"
          >
            No documents found matching your criteria.
          </li>
          <li
            v-for="doc in filteredAndSortedDocuments"
            :key="doc.id"
            class="px-4 py-4 sm:px-6"
          >
            <div class="flex items-center justify-between">
              <p class="text-sm font-medium text-primary-600 truncate">
                {{ doc.filename }}
              </p>
              <div class="ml-2 flex flex-shrink-0">
                <p
                  class="inline-flex rounded-full bg-green-100 px-2 text-xs font-semibold leading-5 text-green-800"
                >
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
              <div
                class="mt-2 flex items-center text-sm text-slate-500 sm:mt-0"
              >
                Uploaded at: {{ new Date(doc.upload_date).toLocaleString() }}
              </div>
            </div>
            <div class="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4">
              <!-- Render Original Image (if available) -->
              <div
                v-if="doc.filepath"
                class="bg-slate-50 p-4 rounded-md border border-slate-200 flex flex-col items-center justify-center"
              >
                <h4
                  class="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2 w-full text-left"
                >
                  Original Document
                </h4>
                <button
                  type="button"
                  @click="
                    triggerFullscreen(
                      api.defaults.baseURL +
                        '/' +
                        doc.filepath.replace(/\\/g, '/'),
                    )
                  "
                  class="block w-full h-full min-h-[150px] relative overflow-hidden rounded border border-slate-200 hover:border-primary-400 transition-colors cursor-zoom-in group"
                >
                  <img
                    :src="
                      api.defaults.baseURL +
                      '/' +
                      doc.filepath.replace(/\\/g, '/')
                    "
                    :alt="doc.filename"
                    class="w-full object-contain max-h-[400px] group-hover:opacity-90 transition-opacity"
                    @error="(e) => (e.target.style.display = 'none')"
                  />
                  <div
                    class="absolute inset-0 bg-black/0 group-hover:bg-black/10 flex items-center justify-center transition-colors"
                  >
                    <span
                      class="bg-white/90 text-slate-800 text-xs py-1 px-3 rounded-full opacity-0 group-hover:opacity-100 transition-opacity font-medium shadow-sm flex items-center space-x-1"
                    >
                      <svg
                        xmlns="http://www.w3.org/2000/svg"
                        class="h-4 w-4"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                      >
                        <path
                          stroke-linecap="round"
                          stroke-linejoin="round"
                          stroke-width="2"
                          d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0zM10 7v3m0 0v3m0-3h3m-3 0H7"
                        />
                      </svg>
                      <span>View Full Screen</span>
                    </span>
                  </div>
                </button>
              </div>

              <!-- Render Extracted Text -->
              <div class="bg-slate-50 p-4 rounded-md border border-slate-200">
                <h4
                  class="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2"
                >
                  Extracted Text
                </h4>
                <pre
                  class="text-sm text-slate-700 whitespace-pre-wrap font-sans max-h-[400px] overflow-y-auto"
                  >{{ doc.extracted_text || "No text extracted." }}</pre
                >
              </div>
            </div>
          </li>
        </ul>
      </section>

      <!-- Fullscreen Image Modal -->
      <div
        v-if="fullscreenImageUrl"
        class="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4 overflow-hidden"
        @click="closeFullscreen"
      >
        <div
          class="relative w-full h-full max-w-7xl mx-auto flex items-center justify-center"
          @click.stop
        >
          <button
            @click="closeFullscreen"
            class="absolute top-4 right-4 bg-white/20 hover:bg-white/40 text-white rounded-full p-2 transition-colors z-10"
            aria-label="Close fullscreen"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              class="h-8 w-8"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </button>
          <img
            :src="fullscreenImageUrl"
            class="max-w-full max-h-full object-contain drop-shadow-2xl rounded"
            alt="Fullscreen preview"
            @click="closeFullscreen"
          />
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
@keyframes progress-stripes {
  from {
    background-position: 1rem 0;
  }
  to {
    background-position: 0 0;
  }
}
.animate-progress-stripes {
  animation: progress-stripes 1s linear infinite;
}
</style>
