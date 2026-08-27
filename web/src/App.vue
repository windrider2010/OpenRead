<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'

import OpenReadIntro from './components/OpenReadIntro.vue'
import {
  submitReadRequest,
  submitWordRequest,
  type ReaderMode,
  type ReadAudioSegment,
  type ReadJobProgressPayload,
  type StoryCompilation,
  type WordExplorerResult,
  type WordJobProgressPayload,
} from './lib/api'
import { captureVideoFrame, waitForVideoMetadata } from './lib/capture'
import { attemptPlayback } from './lib/playback'

const videoRef = ref<HTMLVideoElement | null>(null)
const wordTargetRef = ref<HTMLElement | null>(null)
const audioRef = ref<HTMLAudioElement | null>(null)
const incrementalAudioRef = ref<HTMLAudioElement | null>(null)
const activeStream = ref<MediaStream | null>(null)

const cameraReady = ref(false)
const requestingCamera = ref(false)
const isSubmitting = ref(false)
const needsManualPlay = ref(false)

const readerMode = ref<ReaderMode>('read_page')
const statusMessage = ref('Ready for a story page.')
const errorMessage = ref('')
const recognizedText = ref('')
const audioUrl = ref('')
const story = ref<StoryCompilation | null>(null)
const wordResult = ref<WordExplorerResult | null>(null)
const paragraphsTotal = ref(0)
const paragraphsCompleted = ref(0)
const readyAudioSegments = ref<ReadAudioSegment[]>([])
const currentAudioSegment = ref<ReadAudioSegment | null>(null)
const nextAudioSegmentCursor = ref(0)
const readJobComplete = ref(false)
const incrementalPlaybackFinished = ref(false)
const currentPath = ref(normalizeRoutePath(window.location.pathname))

const activeRoute = computed(() => {
  if (currentPath.value === '/openread') {
    return 'intro'
  }
  return 'reader'
})

const mainButtonLabel = computed(() => {
  if (requestingCamera.value) {
    return 'Opening camera'
  }
  if (isSubmitting.value) {
    return readerMode.value === 'explore_word' ? 'Exploring word' : 'Reading page'
  }
  if (!cameraReady.value) {
    return 'Open Camera'
  }
  return 'Take Photo'
})

const spokenText = computed(() => wordResult.value?.spoken_script || story.value?.spoken_script || recognizedText.value)
const storyTitle = computed(() => {
  if (wordResult.value) {
    return 'Word Explorer'
  }
  return story.value?.title || 'Read Aloud'
})
const storyBeats = computed(() => story.value?.beats ?? [])
const caregiverCues = computed(() => story.value?.caregiver_cues ?? [])
const isFrenchWord = computed(() => wordResult.value?.pronunciation.language_code === 'f')
const hasResult = computed(() => Boolean(spokenText.value || audioUrl.value || story.value || wordResult.value))
const hasIncrementalAudio = computed(() => readyAudioSegments.value.length > 0)
const incrementalPlaybackActive = computed(
  () => readerMode.value === 'read_page' && hasIncrementalAudio.value && !incrementalPlaybackFinished.value,
)
const actionDisabled = computed(() => requestingCamera.value || isSubmitting.value)
const modeHint = computed(() =>
  readerMode.value === 'explore_word'
    ? 'Center one word in the box, then take a photo.'
    : 'Take a photo of one page for a gentle read-aloud.',
)

const progressLabel = computed(() => {
  if (needsManualPlay.value) {
    return 'Tap to begin'
  }
  if (isSubmitting.value && paragraphsTotal.value > 0) {
    return hasIncrementalAudio.value
      ? `${paragraphsCompleted.value}/${paragraphsTotal.value} parts ready`
      : 'Preparing the first words'
  }
  if (incrementalPlaybackActive.value) {
    return 'Reading aloud'
  }
  if (audioUrl.value) {
    return 'Ready to read'
  }
  if (isSubmitting.value) {
    return readerMode.value === 'explore_word' ? 'Finding word' : 'Understanding page'
  }
  return cameraReady.value ? 'Camera ready' : 'OpenRead'
})
const progressPercent = computed(() => {
  if (paragraphsTotal.value <= 0) {
    return 0
  }
  return Math.min(100, Math.max(0, (paragraphsCompleted.value / paragraphsTotal.value) * 100))
})

async function handleMainAction() {
  if (!cameraReady.value) {
    await startCamera()
    return
  }
  await captureAndRead()
}

function setReaderMode(mode: ReaderMode) {
  if (readerMode.value === mode || isSubmitting.value) {
    return
  }
  readerMode.value = mode
  clearResult()
  errorMessage.value = ''
  needsManualPlay.value = false
  statusMessage.value =
    mode === 'explore_word' ? 'Center one word in the box.' : 'Ready for a story page.'
}

async function startCamera() {
  errorMessage.value = ''
  needsManualPlay.value = false

  if (!navigator.mediaDevices?.getUserMedia) {
    errorMessage.value = 'This browser does not expose camera access.'
    statusMessage.value = 'Camera unavailable.'
    return
  }

  requestingCamera.value = true
  statusMessage.value = 'Opening camera...'

  try {
    stopStream()
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: false,
      video: {
        facingMode: { ideal: 'environment' },
        width: { ideal: 1280 },
        height: { ideal: 1920 },
      },
    })
    activeStream.value = stream

    if (videoRef.value) {
      videoRef.value.srcObject = stream
      await waitForVideoMetadata(videoRef.value)
      await videoRef.value.play()
    }

    cameraReady.value = true
    statusMessage.value =
      readerMode.value === 'explore_word' ? 'Center one word in the box.' : 'Place the page in the frame.'
  } catch (error) {
    stopStream()
    const name = error instanceof DOMException ? error.name : ''
    errorMessage.value =
      name === 'NotAllowedError'
        ? 'Camera permission was denied.'
        : 'Unable to open the camera. Please try again.'
    statusMessage.value = 'Camera blocked.'
  } finally {
    requestingCamera.value = false
  }
}

async function captureAndRead() {
  const video = videoRef.value
  if (!video) {
    errorMessage.value = 'Camera preview is not ready.'
    return
  }

  errorMessage.value = ''
  clearResult()
  needsManualPlay.value = false
  paragraphsTotal.value = 0
  paragraphsCompleted.value = 0
  isSubmitting.value = true
  statusMessage.value = readerMode.value === 'explore_word' ? 'Finding the word...' : 'Understanding the page...'

  try {
    const target = readerMode.value === 'explore_word' ? wordTargetRef.value : null
    if (readerMode.value === 'explore_word' && !target) {
      throw new Error('The word target is not ready yet.')
    }
    const image = target ? await captureVideoFrame(video, { target }) : await captureVideoFrame(video)
    if (readerMode.value === 'explore_word') {
      const result = await submitWordRequest(image, 'auto', applyWordProgress)
      recognizedText.value = result.text
      wordResult.value = result.word
      audioUrl.value = result.audio_url
      statusMessage.value = 'Voice is ready.'
    } else {
      const result = await submitReadRequest(image, 'bilingual', 'gemma_vision', applyReadProgress)
      recognizedText.value = result.text
      story.value = result.story
      audioUrl.value = result.audio_url
      readJobComplete.value = true
      statusMessage.value = hasIncrementalAudio.value ? 'Reading aloud.' : 'Audio is ready.'
    }

    await nextTick()
    if (readerMode.value === 'explore_word' && audioRef.value) {
      needsManualPlay.value = await attemptPlayback(audioRef.value)
    } else if (!hasIncrementalAudio.value && audioRef.value) {
      needsManualPlay.value = await attemptPlayback(audioRef.value)
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Read failed.'
    statusMessage.value = 'Read failed.'
  } finally {
    isSubmitting.value = false
  }
}

function clearResult() {
  incrementalAudioRef.value?.pause()
  audioRef.value?.pause()
  recognizedText.value = ''
  audioUrl.value = ''
  story.value = null
  wordResult.value = null
  paragraphsTotal.value = 0
  paragraphsCompleted.value = 0
  readyAudioSegments.value = []
  currentAudioSegment.value = null
  nextAudioSegmentCursor.value = 0
  readJobComplete.value = false
  incrementalPlaybackFinished.value = false
}

function applyReadProgress(progress: ReadJobProgressPayload) {
  paragraphsTotal.value = progress.paragraphs_total
  paragraphsCompleted.value = progress.paragraphs_completed

  if (progress.text) {
    recognizedText.value = progress.text
  }
  if (progress.story) {
    story.value = progress.story
  }
  syncReadyAudioSegments(progress.audio_segments ?? [])
  readJobComplete.value = progress.status === 'completed'

  if (progress.stage === 'story_compile') {
    statusMessage.value = 'Finding the story order...'
    return
  }
  if (progress.stage === 'ocr') {
    statusMessage.value = 'Checking printed words...'
    return
  }
  if (progress.stage === 'tts') {
    statusMessage.value = hasIncrementalAudio.value
      ? 'Reading aloud while the rest gets ready...'
      : 'Making the first words speak...'
    return
  }
  if (progress.stage === 'completed') {
    statusMessage.value = hasIncrementalAudio.value ? 'Reading aloud.' : 'Audio is ready.'
    finishIncrementalPlaybackIfDone()
    return
  }
  if (progress.stage === 'failed') {
    statusMessage.value = 'Read failed.'
    errorMessage.value = progress.error || 'Read failed.'
    return
  }
  statusMessage.value = 'Waiting for the reader...'
}

function syncReadyAudioSegments(segments: ReadAudioSegment[]) {
  const knownIndexes = new Set(readyAudioSegments.value.map((segment) => segment.segment_index))
  const additions = segments.filter((segment) => !knownIndexes.has(segment.segment_index))
  if (!additions.length) {
    return
  }

  readyAudioSegments.value = [...readyAudioSegments.value, ...additions].sort(
    (left, right) => left.segment_index - right.segment_index,
  )
  void startNextAudioSegment()
}

async function startNextAudioSegment() {
  if (currentAudioSegment.value || nextAudioSegmentCursor.value >= readyAudioSegments.value.length) {
    finishIncrementalPlaybackIfDone()
    return
  }

  currentAudioSegment.value = readyAudioSegments.value[nextAudioSegmentCursor.value] ?? null
  nextAudioSegmentCursor.value += 1
  await nextTick()
  if (!incrementalAudioRef.value) {
    return
  }

  needsManualPlay.value = await attemptPlayback(incrementalAudioRef.value)
  if (!needsManualPlay.value) {
    statusMessage.value = readJobComplete.value
      ? 'Reading aloud.'
      : 'Reading aloud while the rest gets ready...'
  }
}

function handleAudioSegmentEnded() {
  currentAudioSegment.value = null
  needsManualPlay.value = false
  void startNextAudioSegment()
}

function finishIncrementalPlaybackIfDone() {
  if (
    readJobComplete.value &&
    !currentAudioSegment.value &&
    nextAudioSegmentCursor.value >= readyAudioSegments.value.length
  ) {
    incrementalPlaybackFinished.value = true
    statusMessage.value = 'Story finished. Ready to play again.'
  }
}

function applyWordProgress(progress: WordJobProgressPayload) {
  paragraphsTotal.value = progress.paragraphs_total
  paragraphsCompleted.value = progress.paragraphs_completed

  if (progress.text) {
    recognizedText.value = progress.text
  }
  if (progress.word) {
    wordResult.value = progress.word
  }

  if (progress.stage === 'word_detect') {
    statusMessage.value = 'Finding the word...'
    return
  }
  if (progress.stage === 'tts') {
    statusMessage.value = 'Making the meaning speak...'
    return
  }
  if (progress.stage === 'completed') {
    statusMessage.value = 'Voice is ready.'
    return
  }
  if (progress.stage === 'failed') {
    statusMessage.value = 'Word lookup failed.'
    errorMessage.value = progress.error || 'Word lookup failed.'
    return
  }
  statusMessage.value = 'Waiting for Word Explorer...'
}

async function playAudio() {
  if (incrementalPlaybackActive.value) {
    if (!currentAudioSegment.value) {
      await startNextAudioSegment()
      return
    }
    if (incrementalAudioRef.value) {
      needsManualPlay.value = await attemptPlayback(incrementalAudioRef.value)
    }
  } else if (audioRef.value) {
    needsManualPlay.value = await attemptPlayback(audioRef.value)
  }
}

function pageMomentLabel(kind: string) {
  return kind === 'illustration' ? 'Picture' : 'Words'
}

function stopStream() {
  activeStream.value?.getTracks().forEach((track) => track.stop())
  activeStream.value = null
  cameraReady.value = false
}

function normalizeRoutePath(path: string) {
  const normalized = path.replace(/\/+$/, '') || '/'
  if (
    normalized === '/openread/demo' ||
    normalized === '/demo/openread-cinematic.html' ||
    normalized === '/demo/openread-cinematic'
  ) {
    return '/openread'
  }
  return normalized.toLowerCase()
}

function syncRoute() {
  currentPath.value = normalizeRoutePath(window.location.pathname)
  applyRouteSideEffects()
}

function navigateTo(path: string) {
  const normalized = normalizeRoutePath(path)
  if (currentPath.value !== normalized) {
    window.history.pushState({}, '', path)
  }
  currentPath.value = normalized
  applyRouteSideEffects()
  window.scrollTo(0, 0)
}

function applyRouteSideEffects() {
  if (window.location.pathname !== currentPath.value && currentPath.value === '/openread') {
    window.history.replaceState({}, '', currentPath.value)
  }
  if (activeRoute.value !== 'reader') {
    stopStream()
  }
  if (activeRoute.value === 'intro') {
    document.title = 'OpenRead | Picture-book read-aloud'
    return
  }
  document.title = 'OpenRead'
}

onMounted(() => {
  applyRouteSideEffects()
  window.addEventListener('popstate', syncRoute)
})

onBeforeUnmount(() => {
  window.removeEventListener('popstate', syncRoute)
  stopStream()
})
</script>

<template>
  <OpenReadIntro v-if="activeRoute === 'intro'" @navigate="navigateTo" />
  <main v-else class="reader-shell">
    <section class="reader-screen" aria-label="OpenRead">
      <header class="reader-header">
        <h1 class="brand-mark">OpenRead</h1>
        <p class="reader-subheader">When you want to read, but the moment gets in the way.</p>
      </header>

      <section class="mode-panel" aria-label="OpenRead mode">
        <div class="mode-toggle" role="group" aria-label="Choose reading mode">
          <button
            type="button"
            :class="{ active: readerMode === 'read_page' }"
            :aria-pressed="readerMode === 'read_page'"
            :disabled="isSubmitting"
            @click="setReaderMode('read_page')"
          >
            Read Page
          </button>
          <button
            type="button"
            :class="{ active: readerMode === 'explore_word' }"
            :aria-pressed="readerMode === 'explore_word'"
            :disabled="isSubmitting"
            @click="setReaderMode('explore_word')"
          >
            Explore Word
          </button>
        </div>
        <p>{{ modeHint }}</p>
      </section>

      <section
        class="camera-window"
        :class="{ live: cameraReady, busy: isSubmitting, complete: hasResult, 'word-mode': readerMode === 'explore_word' }"
      >
        <video
          ref="videoRef"
          class="camera-preview"
          autoplay
          muted
          playsinline
          aria-label="Camera preview"
        ></video>

        <div v-if="!cameraReady" class="storybook-placeholder" aria-hidden="true">
          <img src="/openread/reader-placeholder.jpg" alt="" fetchpriority="high" />
          <p>The fox looked up.</p>
        </div>

        <div class="page-frame" aria-hidden="true"></div>
        <div
          v-if="cameraReady && readerMode === 'explore_word'"
          ref="wordTargetRef"
          class="word-target"
          aria-hidden="true"
        ></div>

        <div v-if="isSubmitting" class="reading-veil" aria-live="polite">
          <div class="reading-pulse"></div>
          <span>{{ statusMessage }}</span>
        </div>
      </section>

      <button
        class="magic-button"
        data-testid="main-action"
        type="button"
        :disabled="actionDisabled"
        @click="handleMainAction"
      >
        <span class="button-glow" aria-hidden="true"></span>
        <span>{{ mainButtonLabel }}</span>
      </button>

      <section class="status-strip" :class="{ error: errorMessage }" aria-live="polite">
        <div class="status-copy">
          <span>{{ errorMessage || statusMessage }}</span>
          <small>{{ progressLabel }}</small>
        </div>
        <div
          v-if="isSubmitting && paragraphsTotal > 0"
          class="segment-progress"
          role="progressbar"
          :aria-valuenow="paragraphsCompleted"
          aria-valuemin="0"
          :aria-valuemax="paragraphsTotal"
        >
          <span :style="{ width: `${progressPercent}%` }"></span>
        </div>
      </section>

      <section v-if="hasResult" class="story-output" aria-live="polite">
        <div class="story-heading">
          <p>{{ storyTitle }}</p>
          <span>{{ progressLabel }}</span>
        </div>

        <div v-if="wordResult" class="word-result" data-testid="word-result">
          <div class="word-hero">
            <span>Photographed word</span>
            <strong>{{ wordResult.selected_word }}</strong>
          </div>
          <div v-if="isFrenchWord" class="word-language-guide" data-testid="french-word-guide">
            <div class="word-guide-block english-meaning">
              <span>Meaning in English</span>
              <p data-testid="word-explanation">{{ wordResult.kid_explanation }}</p>
            </div>
            <div v-if="wordResult.french_equivalent" class="word-guide-block">
              <span>En français</span>
              <p>{{ wordResult.french_equivalent }}</p>
            </div>
          </div>
          <p v-else class="word-meaning" data-testid="word-explanation">{{ wordResult.kid_explanation }}</p>
          <dl class="word-detail-list">
            <template v-if="wordResult.pronunciation_hint">
              <dt>Say it</dt>
              <dd>{{ wordResult.pronunciation_hint }}</dd>
            </template>
            <template v-if="wordResult.part_of_speech">
              <dt>Kind</dt>
              <dd>{{ wordResult.part_of_speech }}</dd>
            </template>
            <template v-if="wordResult.grammatical_gender">
              <dt>Gender</dt>
              <dd>{{ wordResult.grammatical_gender }}</dd>
            </template>
            <template v-if="wordResult.example_sentence">
              <dt>{{ isFrenchWord ? 'French example' : 'Try it' }}</dt>
              <dd>{{ wordResult.example_sentence }}</dd>
            </template>
            <template v-if="wordResult.english_translation">
              <dt>In English</dt>
              <dd>{{ wordResult.english_translation }}</dd>
            </template>
            <template v-if="wordResult.usage_note">
              <dt>Good to know</dt>
              <dd>{{ wordResult.usage_note }}</dd>
            </template>
          </dl>
        </div>

        <div v-else class="spoken-script" data-testid="story-text">
          {{ spokenText }}
        </div>

        <button
          v-if="needsManualPlay"
          class="start-reading-action"
          type="button"
          aria-label="Start reading the story aloud"
          @click="playAudio"
        >
          <span>Start Reading</span>
          <small>Tap once to hear the story.</small>
        </button>

        <audio
          v-if="incrementalPlaybackActive"
          ref="incrementalAudioRef"
          class="audio-player"
          controls
          :src="currentAudioSegment?.audio_url"
          :aria-label="`Current audio part for ${storyTitle}`"
          data-testid="incremental-audio"
          @ended="handleAudioSegmentEnded"
        ></audio>

        <audio
          v-else-if="audioUrl"
          ref="audioRef"
          class="audio-player"
          controls
          :src="audioUrl"
          :aria-label="`Audio for ${storyTitle}`"
        ></audio>

        <div v-if="storyBeats.length" class="story-section">
          <h2>Reading Order</h2>
          <ol class="beat-list">
            <li v-for="beat in storyBeats" :key="beat.beat_id" class="beat-item">
              <span>{{ pageMomentLabel(beat.kind) }}</span>
              <p>{{ beat.narration }}</p>
            </li>
          </ol>
        </div>

        <div v-if="caregiverCues.length" class="story-section cue-section">
          <h2>Questions to Ask</h2>
          <ul class="cue-list">
            <li v-for="cue in caregiverCues" :key="cue.cue_id">
              {{ cue.cue }}
            </li>
          </ul>
        </div>
      </section>
    </section>
  </main>
</template>
