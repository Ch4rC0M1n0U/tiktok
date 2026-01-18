<template>
  <div class="px-4 sm:px-0">
    <!-- Header -->
    <div class="mb-8">
      <h2 class="text-3xl font-bold text-gray-900">Surveillance TikTok</h2>
      <p class="mt-2 text-sm text-gray-700">
        Surveillez les lives TikTok en temps réel et enregistrez automatiquement.
      </p>
    </div>

    <!-- Stats -->
    <div class="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 mb-8">
      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <svg class="h-6 w-6 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
              </svg>
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Comptes surveillés</dt>
                <dd class="text-lg font-semibold text-gray-900">{{ accounts.length }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <svg class="h-6 w-6 text-red-400" fill="currentColor" viewBox="0 0 20 20">
                <circle cx="10" cy="10" r="8" />
              </svg>
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Lives en cours</dt>
                <dd class="text-lg font-semibold text-gray-900">{{ activeLives }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white overflow-hidden shadow rounded-lg">
        <div class="p-5">
          <div class="flex items-center">
            <div class="flex-shrink-0">
              <svg class="h-6 w-6 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 4v16M17 4v16M3 8h4m10 0h4M3 12h18M3 16h4m10 0h4M4 20h16a1 1 0 001-1V5a1 1 0 00-1-1H4a1 1 0 00-1 1v14a1 1 0 001 1z" />
              </svg>
            </div>
            <div class="ml-5 w-0 flex-1">
              <dl>
                <dt class="text-sm font-medium text-gray-500 truncate">Enregistrements</dt>
                <dd class="text-lg font-semibold text-gray-900">{{ totalRecordings }}</dd>
              </dl>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Add Account Form -->
    <div class="bg-white shadow sm:rounded-lg mb-8">
      <div class="px-4 py-5 sm:p-6">
        <h3 class="text-lg leading-6 font-medium text-gray-900">
          Ajouter un compte
        </h3>
        <div class="mt-2 max-w-xl text-sm text-gray-500">
          <p>Entrez le nom d'utilisateur TikTok (sans @) à surveiller.</p>
        </div>
        <form @submit.prevent="addAccount" class="mt-5 sm:flex sm:items-center">
          <div class="w-full sm:max-w-xs">
            <label for="username" class="sr-only">Username</label>
            <input
              type="text"
              v-model="newUsername"
              id="username"
              class="shadow-sm focus:ring-indigo-500 focus:border-indigo-500 block w-full sm:text-sm border-gray-300 rounded-md px-3 py-2 border"
              placeholder="username"
            />
          </div>
          <button
            type="submit"
            class="mt-3 w-full inline-flex items-center justify-center px-4 py-2 border border-transparent shadow-sm font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 sm:mt-0 sm:ml-3 sm:w-auto sm:text-sm"
          >
            Ajouter
          </button>
        </form>
      </div>
    </div>

    <!-- Accounts List -->
    <div class="bg-white shadow overflow-hidden sm:rounded-md">
      <div class="px-4 py-5 sm:px-6">
        <h3 class="text-lg leading-6 font-medium text-gray-900">
          Comptes surveillés
        </h3>
      </div>
      <ul role="list" class="divide-y divide-gray-200">
        <li v-for="account in accounts" :key="account.id" class="px-4 py-4 sm:px-6">
          <div class="flex items-center justify-between">
            <div class="flex items-center">
              <div class="flex-shrink-0">
                <span v-if="account.is_live" class="relative flex h-3 w-3">
                  <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                  <span class="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
                </span>
                <span v-else class="inline-flex rounded-full h-3 w-3 bg-gray-300"></span>
              </div>
              <div class="ml-4">
                <div class="text-sm font-medium text-gray-900">
                  @{{ account.username }}
                </div>
                <div class="text-sm text-gray-500">
                  {{ account.is_live ? '🔴 En direct' : 'Hors ligne' }}
                </div>
              </div>
            </div>
            <div class="flex items-center space-x-2">
              <button
                @click="toggleAccount(account.username)"
                :class="[
                  account.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800',
                  'px-3 py-1 rounded-full text-xs font-medium'
                ]"
              >
                {{ account.is_active ? 'Actif' : 'Inactif' }}
              </button>
              <button
                @click="deleteAccount(account.username)"
                class="text-red-600 hover:text-red-900"
              >
                <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </button>
            </div>
          </div>
        </li>
      </ul>
    </div>

    <!-- Live Chat (if active) -->
    <div v-if="activeLives > 0" class="mt-8 bg-white shadow overflow-hidden sm:rounded-lg">
      <div class="px-4 py-5 sm:px-6 border-b border-gray-200">
        <h3 class="text-lg leading-6 font-medium text-gray-900">
          💬 Chat en direct
        </h3>
      </div>
      <div class="px-4 py-5 sm:p-6 h-96 overflow-y-auto" ref="chatContainer">
        <div v-for="(message, index) in liveMessages" :key="index" class="mb-3">
          <div class="flex items-start">
            <span v-if="message.type === 'comment'" class="flex-shrink-0 inline-block h-8 w-8 rounded-full bg-indigo-100 text-indigo-600 flex items-center justify-center text-xs font-medium">
              💬
            </span>
            <span v-else-if="message.type === 'like'" class="flex-shrink-0 inline-block h-8 w-8 rounded-full bg-red-100 text-red-600 flex items-center justify-center text-xs">
              ❤️
            </span>
            <span v-else-if="message.type === 'gift'" class="flex-shrink-0 inline-block h-8 w-8 rounded-full bg-yellow-100 text-yellow-600 flex items-center justify-center text-xs">
              🎁
            </span>
            <span v-else class="flex-shrink-0 inline-block h-8 w-8 rounded-full bg-green-100 text-green-600 flex items-center justify-center text-xs">
              ➕
            </span>
            <div class="ml-3 flex-1">
              <p class="text-sm font-medium text-gray-900">{{ message.nickname || message.user_id }}</p>
              <p class="text-sm text-gray-500">
                <span v-if="message.type === 'comment'">{{ message.message }}</span>
                <span v-else-if="message.type === 'like'">{{ message.count }} likes</span>
                <span v-else-if="message.type === 'gift'">{{ message.gift_name }} x{{ message.count }}</span>
                <span v-else>a suivi</span>
              </p>
              <p class="text-xs text-gray-400">{{ formatTime(message.timestamp) }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import axios from 'axios'

const accounts = ref([])
const newUsername = ref('')
const activeLives = ref(0)
const totalRecordings = ref(0)
const liveMessages = ref([])
const chatContainer = ref(null)

let socket = null

onMounted(async () => {
  await loadAccounts()
  await loadRecordings()
  connectWebSocket()
})

watch(() => liveMessages.value.length, async () => {
  await nextTick()
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
})

const loadAccounts = async () => {
  try {
    const response = await axios.get('/api/accounts')
    accounts.value = response.data
    activeLives.value = accounts.value.filter(a => a.is_live).length
  } catch (error) {
    console.error('Error loading accounts:', error)
  }
}

const loadRecordings = async () => {
  try {
    const response = await axios.get('/api/recordings')
    totalRecordings.value = response.data.length
  } catch (error) {
    console.error('Error loading recordings:', error)
  }
}

const addAccount = async () => {
  if (!newUsername.value.trim()) return
  
  try {
    await axios.post(`/api/accounts?username=${newUsername.value}`)
    newUsername.value = ''
    await loadAccounts()
  } catch (error) {
    alert('Erreur lors de l\'ajout du compte')
  }
}

const toggleAccount = async (username) => {
  try {
    await axios.post(`/api/accounts/${username}/toggle`)
    await loadAccounts()
  } catch (error) {
    alert('Erreur lors de la modification du compte')
  }
}

const deleteAccount = async (username) => {
  if (!confirm(`Supprimer @${username} ?`)) return
  
  try {
    await axios.delete(`/api/accounts/${username}`)
    await loadAccounts()
  } catch (error) {
    alert('Erreur lors de la suppression du compte')
  }
}

const connectWebSocket = () => {
  socket = new WebSocket(`ws://${window.location.host}/ws`)
  
  socket.onmessage = (event) => {
    const data = JSON.parse(event.data)
    
    switch (data.type) {
      case 'live_started':
        console.log('Live started:', data.data)
        loadAccounts()
        break
      case 'live_ended':
        console.log('Live ended:', data.data)
        loadAccounts()
        loadRecordings()
        break
      case 'chat_message':
        liveMessages.value.push(data.data)
        if (liveMessages.value.length > 100) {
          liveMessages.value.shift()
        }
        break
      case 'viewers':
        console.log('Viewers:', data.data)
        break
    }
  }
  
  socket.onerror = (error) => {
    console.error('WebSocket error:', error)
  }
  
  socket.onclose = () => {
    console.log('WebSocket closed, reconnecting...')
    setTimeout(connectWebSocket, 3000)
  }
}

const formatTime = (timestamp) => {
  return new Date(timestamp).toLocaleTimeString('fr-FR')
}
</script>
