<template>
  <div class="px-4 sm:px-0">
    <div class="mb-8">
      <h2 class="text-3xl font-bold text-gray-900">Enregistrements</h2>
      <p class="mt-2 text-sm text-gray-700">
        Tous les lives TikTok enregistrés avec leur chat.
      </p>
    </div>

    <div v-if="recordings.length === 0" class="text-center py-12">
      <p class="text-gray-500">Aucun enregistrement disponible pour le moment.</p>
    </div>

    <div v-else class="bg-white shadow overflow-hidden sm:rounded-md">
      <ul role="list" class="divide-y divide-gray-200">
        <li v-for="recording in recordings" :key="recording.id">
          <div class="px-4 py-4 sm:px-6">
            <div class="flex items-center justify-between">
              <div class="flex-1">
                <p class="text-sm font-medium text-indigo-600 truncate">
                  @{{ recording.username }}
                </p>
                <p class="mt-1 text-sm text-gray-500">
                  {{ formatDate(recording.started_at) }}
                </p>
                <div class="mt-2 flex items-center text-sm text-gray-500">
                  <svg class="flex-shrink-0 mr-1.5 h-5 w-5 text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clip-rule="evenodd" />
                  </svg>
                  <span>{{ formatDuration(recording.duration_seconds) }}</span>
                  <span class="mx-2">•</span>
                  <span>{{ recording.message_count }} messages</span>
                  <span class="mx-2">•</span>
                  <span>👁️ {{ recording.viewer_count_max }} viewers max</span>
                </div>
              </div>
              <div class="flex space-x-2">
                <a
                  :href="`/api/recordings/${recording.id}/video`"
                  target="_blank"
                  class="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                >
                  📥 Vidéo
                </a>
                <button
                  @click="viewChat(recording.id)"
                  class="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                >
                  💬 Chat
                </button>
              </div>
            </div>
          </div>
        </li>
      </ul>
    </div>

    <!-- Chat Modal -->
    <div v-if="selectedChat" class="fixed z-10 inset-0 overflow-y-auto" @click="selectedChat = null">
      <div class="flex items-end justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0">
        <div class="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity"></div>
        <div class="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-2xl sm:w-full" @click.stop>
          <div class="bg-white px-4 pt-5 pb-4 sm:p-6 sm:pb-4">
            <h3 class="text-lg leading-6 font-medium text-gray-900 mb-4">
              Chat - @{{ selectedChat.username }}
            </h3>
            <div class="max-h-96 overflow-y-auto">
              <div v-for="(message, index) in selectedChat.messages" :key="index" class="mb-3 p-3 bg-gray-50 rounded">
                <div class="flex items-start">
                  <span class="text-lg mr-2">
                    {{ message.type === 'comment' ? '💬' : message.type === 'like' ? '❤️' : message.type === 'gift' ? '🎁' : '➕' }}
                  </span>
                  <div class="flex-1">
                    <p class="text-sm font-medium text-gray-900">{{ message.nickname || message.user_id }}</p>
                    <p class="text-sm text-gray-600">
                      <span v-if="message.type === 'comment'">{{ message.message }}</span>
                      <span v-else-if="message.type === 'like'">{{ message.count }} likes</span>
                      <span v-else-if="message.type === 'gift'">{{ message.gift_name }} x{{ message.count }}</span>
                      <span v-else>followed</span>
                    </p>
                    <p class="text-xs text-gray-400 mt-1">{{ formatTime(message.timestamp) }}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div class="bg-gray-50 px-4 py-3 sm:px-6 sm:flex sm:flex-row-reverse">
            <button
              type="button"
              @click="selectedChat = null"
              class="mt-3 w-full inline-flex justify-center rounded-md border border-gray-300 shadow-sm px-4 py-2 bg-white text-base font-medium text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 sm:mt-0 sm:ml-3 sm:w-auto sm:text-sm"
            >
              Fermer
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const recordings = ref([])
const selectedChat = ref(null)

onMounted(async () => {
  await loadRecordings()
})

const loadRecordings = async () => {
  try {
    const response = await axios.get('/api/recordings')
    recordings.value = response.data
  } catch (error) {
    console.error('Error loading recordings:', error)
  }
}

const viewChat = async (recordingId) => {
  try {
    const response = await axios.get(`/api/recordings/${recordingId}/chat`)
    const recording = recordings.value.find(r => r.id === recordingId)
    selectedChat.value = {
      username: recording.username,
      messages: response.data
    }
  } catch (error) {
    alert('Erreur lors du chargement du chat')
  }
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('fr-FR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const formatDuration = (seconds) => {
  if (!seconds) return '0s'
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const secs = seconds % 60
  return `${hours}h ${minutes}m ${secs}s`
}

const formatTime = (timestamp) => {
  return new Date(timestamp).toLocaleTimeString('fr-FR')
}
</script>
