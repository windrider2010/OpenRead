<script setup lang="ts">
const emit = defineEmits<{
  navigate: [path: string]
}>()

function go(path: string) {
  emit('navigate', path)
}
</script>

<template>
  <main class="project-site">
    <nav class="site-nav" aria-label="OpenRead project navigation">
      <button class="wordmark" type="button" @click="go('/')">OPENREAD</button>
      <div class="nav-links">
        <a href="#how-it-works">How it works</a>
        <a href="#architecture">Architecture</a>
        <a href="#trust">Trust</a>
        <a href="https://github.com/windrider2010/OpenRead" target="_blank" rel="noreferrer">GitHub</a>
      </div>
      <button class="nav-reader" type="button" @click="go('/')">Try Reader</button>
    </nav>

    <section class="hero" aria-labelledby="project-title">
      <div class="hero-copy">
        <p class="eyebrow">An open-source reading layer for physical picture books</p>
        <h1 id="project-title">Turn one picture-book page into a read-aloud.</h1>
        <p class="hero-summary">
          Take one photo. OpenRead understands the page as a visual story, reconstructs its reading order, keeps
          the printed words visible, and starts speaking as soon as the first audio segment is ready.
        </p>
        <div class="hero-actions">
          <button class="button-primary" type="button" @click="go('/')">Try the Reader</button>
          <a class="button-secondary" href="https://github.com/windrider2010/OpenRead" target="_blank" rel="noreferrer">
            View on GitHub
          </a>
        </div>
        <p class="trust-line">Open source · Self-hostable · No account · Built for physical books</p>
      </div>

      <div class="hero-product" aria-label="OpenRead reader showing incremental page playback">
        <div class="device-crop hero-device">
          <img
            src="/openread/read-page-product.jpg"
            alt="OpenRead Read Page interface recognizing a fox picture-book page and preparing audio parts"
            fetchpriority="high"
          />
        </div>
        <div class="segment-status" aria-label="Two of four audio parts ready">
          <span class="is-ready"></span>
          <span class="is-ready"></span>
          <span class="is-building"></span>
          <span></span>
        </div>
      </div>

      <ol class="hero-pipeline" aria-label="OpenRead output flow">
        <li>
          <span>01</span>
          <div>
            <strong>Page</strong>
            <p>One physical page photo</p>
          </div>
        </li>
        <li>
          <span>02</span>
          <div>
            <strong>Story Plan</strong>
            <p>Order, source, context, cues</p>
          </div>
        </li>
        <li>
          <span>03</span>
          <div>
            <strong>Audio segments</strong>
            <p>Ready parts play first</p>
          </div>
        </li>
      </ol>
    </section>

    <section id="how-it-works" class="section how-section" aria-labelledby="how-title">
      <div class="section-heading">
        <p class="eyebrow">How it works</p>
        <h2 id="how-title">One photo. Three steps.</h2>
      </div>

      <ol class="steps">
        <li>
          <span>01</span>
          <h3>Capture</h3>
          <p>Take a photo of a physical picture-book page.</p>
        </li>
        <li>
          <span>02</span>
          <h3>Understand</h3>
          <p>Gemma examines the whole page and produces a validated reading plan.</p>
        </li>
        <li>
          <span>03</span>
          <h3>Speak</h3>
          <p>Kokoro creates segments incrementally so the first ready words can play sooner.</p>
        </li>
      </ol>

      <div class="video-row">
        <div class="video-copy">
          <p class="eyebrow">Two-minute introduction</p>
          <h3>The reading moment behind the project.</h3>
          <p>
            See why OpenRead focuses on one physical page, a caregiver who stays present, and a reading workflow
            with as little friction as possible.
          </p>
        </div>
        <div class="video-frame">
          <iframe
            title="OpenRead video introduction"
            src="https://www.youtube-nocookie.com/embed/4U14vyYP_Ck?rel=0"
            loading="lazy"
            referrerpolicy="strict-origin-when-cross-origin"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
            allowfullscreen
          ></iframe>
        </div>
      </div>
    </section>

    <section id="architecture" class="section architecture-section" aria-labelledby="architecture-title">
      <div class="architecture-copy">
        <p class="eyebrow">The Story Compiler</p>
        <h2 id="architecture-title">A picture book is not a document.</h2>
        <p class="architecture-lede">OCR extracts text. OpenRead compiles a page into a reading experience.</p>
      </div>

      <div class="pipeline-comparison">
        <article class="ocr-pipeline">
          <p class="pipeline-label">OCR-style pipeline</p>
          <ol>
            <li>Image</li>
            <li>Text blocks</li>
            <li>Text to speech</li>
          </ol>
          <p class="pipeline-note">Useful for documents with a predictable reading order.</p>
        </article>

        <article class="openread-pipeline">
          <p class="pipeline-label">OpenRead</p>
          <div class="pipeline-entry">Page image</div>
          <div class="story-plan">
            <strong>Structured Story Plan</strong>
            <ul>
              <li>ordered beats</li>
              <li>visible source text</li>
              <li>illustration context</li>
              <li>caregiver cues</li>
              <li>spoken_script</li>
              <li>TTS segments</li>
            </ul>
          </div>
          <div class="pipeline-output">Incremental Kokoro audio</div>
        </article>
      </div>

      <p class="architecture-footnote">
        The structured plan makes reading order, generated context, on-screen guidance, and child-facing speech
        separately validatable and auditable before audio is produced.
      </p>
    </section>

    <section class="section modes-section" aria-labelledby="modes-title">
      <div class="section-heading modes-heading">
        <p class="eyebrow">Two focused modes</p>
        <h2 id="modes-title">Read the page. Explore the word.</h2>
        <p>OpenRead keeps the interface narrow while giving each reading moment its own structured workflow.</p>
      </div>

      <div class="mode-panels">
        <article class="mode-panel">
          <div class="mode-copy">
            <span>01 / Read Page</span>
            <h3>The whole visual story, in a natural order.</h3>
            <p>
              One page photo becomes ordered story beats with visible text preserved, brief illustration context
              only when useful, and caregiver questions kept on screen.
            </p>
            <ul>
              <li>Nonlinear reading-order reconstruction</li>
              <li>Structured, inspectable story plan</li>
              <li>Incremental playback plus final replay audio</li>
            </ul>
          </div>
          <div class="mode-visual">
            <div class="device-crop mode-device">
              <img
                src="/openread/read-page-product.jpg"
                alt="OpenRead Read Page mode showing an illustrated fox page and incremental audio progress"
                loading="lazy"
              />
            </div>
          </div>
        </article>

        <article class="mode-panel reverse">
          <div class="mode-copy">
            <span>02 / Explore Word</span>
            <h3>One printed word, clearly seen and heard.</h3>
            <p>
              Center one word in the camera target. OpenRead preserves its photographed spelling, handles
              pronunciation separately, and returns a child-friendly meaning and example.
            </p>
            <ul>
              <li>Targeted browser-side crop with nearby context</li>
              <li>Validated pronunciation for the isolated word</li>
              <li>French and English voice routing with visual translation and grammar guidance</li>
            </ul>
          </div>
          <div class="mode-visual">
            <div class="device-crop mode-device">
              <img
                src="/openread/word-explorer-product.jpg"
                alt="OpenRead Explore Word mode explaining the French word renard with bilingual guidance"
                loading="lazy"
              />
            </div>
          </div>
        </article>
      </div>
    </section>

    <section id="trust" class="section trust-section" aria-labelledby="trust-title">
      <div class="section-heading trust-heading">
        <p class="eyebrow">Privacy and control</p>
        <h2 id="trust-title">Trust by architecture.</h2>
        <p>Concrete boundaries matter more than broad privacy promises.</p>
      </div>

      <div class="trust-list">
        <article>
          <span>01</span>
          <h3>No account required</h3>
          <p>The current public reader does not require a child or family profile.</p>
        </article>
        <article>
          <span>02</span>
          <h3>No durable page-photo storage</h3>
          <p>Uploaded page photos are processed by the application but are not durably stored by OpenRead.</p>
        </article>
        <article>
          <span>03</span>
          <h3>Auditable story plans</h3>
          <p>Source text, generated narration, caregiver cues, and spoken output are structurally separated.</p>
        </article>
        <article>
          <span>04</span>
          <h3>Self-hostable</h3>
          <p>The application and orchestration layer are open source and can be deployed independently.</p>
        </article>
      </div>

      <p class="provider-note">
        Page images cross the boundary of the inference provider configured by the operator. Provider retention is
        governed by that provider's terms and deployment settings.
      </p>
    </section>

    <section class="open-section" aria-labelledby="open-title">
      <div>
        <p class="eyebrow">Built in the open</p>
        <h2 id="open-title">A public-interest reading layer.</h2>
        <p>
          OpenRead is an independent open-source project for early-literacy access. Run it, inspect it, benchmark
          it, or build on it.
        </p>
        <p class="stack-line">Vue → FastAPI → Gemma 4 → Kokoro</p>
      </div>
      <div class="open-actions">
        <a class="button-secondary" href="https://github.com/windrider2010/OpenRead" target="_blank" rel="noreferrer">
          View GitHub
        </a>
        <button class="button-primary" type="button" @click="go('/')">Try OpenRead</button>
      </div>
    </section>

    <footer class="site-footer">
      <p>Maintained by Hewei Li with infrastructure support from Sperion LLC.</p>
      <a href="https://github.com/windrider2010/OpenRead" target="_blank" rel="noreferrer">Apache-2.0 · GitHub</a>
    </footer>
  </main>
</template>

<style scoped>
.project-site {
  --paper: #f3efe5;
  --paper-light: #faf8f2;
  --ink: #242126;
  --muted: #68636a;
  --line: #cbc4b8;
  --violet: #5d467e;
  --violet-dark: #3e2b61;
  --yellow: #ead48a;
  width: 100%;
  min-height: 100svh;
  color: var(--ink);
  background: var(--paper);
  font-family: Inter, "Avenir Next", "Segoe UI", system-ui, sans-serif;
}

.project-site *,
.project-site *::before,
.project-site *::after {
  box-sizing: border-box;
}

.project-site button,
.project-site a {
  -webkit-tap-highlight-color: transparent;
}

.site-nav,
.hero,
.section,
.open-section,
.site-footer {
  width: min(100% - 48px, 1240px);
  margin-inline: auto;
}

.site-nav {
  min-height: 74px;
  display: grid;
  grid-template-columns: 1fr auto auto;
  align-items: center;
  gap: 34px;
  border-bottom: 1px solid var(--line);
}

.wordmark,
.nav-reader,
.button-primary {
  border: 0;
  cursor: pointer;
}

.wordmark {
  width: fit-content;
  padding: 12px 0;
  color: var(--ink);
  background: transparent;
  font-size: 0.86rem;
  font-weight: 850;
  letter-spacing: 0;
}

.wordmark::first-letter {
  color: var(--violet);
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 30px;
}

.nav-links a,
.site-footer a {
  color: var(--ink);
  font-size: 0.82rem;
  font-weight: 700;
  text-decoration: none;
}

.nav-links a:hover,
.site-footer a:hover,
.button-secondary:hover {
  color: var(--violet);
}

.nav-reader,
.button-primary,
.button-secondary {
  min-height: 46px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 22px;
  border-radius: 2px;
  font-size: 0.84rem;
  font-weight: 800;
  text-decoration: none;
}

.nav-reader,
.button-primary {
  color: #fff;
  background: var(--violet);
}

.nav-reader:hover,
.button-primary:hover {
  background: var(--violet-dark);
}

.button-secondary {
  border: 1px solid var(--line);
  color: var(--ink);
  background: transparent;
}

.wordmark:focus-visible,
.nav-reader:focus-visible,
.button-primary:focus-visible,
.button-secondary:focus-visible,
.nav-links a:focus-visible,
.site-footer a:focus-visible {
  outline: 3px solid rgba(93, 70, 126, 0.34);
  outline-offset: 4px;
}

.hero {
  min-height: 770px;
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(300px, 0.72fr) minmax(210px, 0.55fr);
  align-items: center;
  gap: 42px;
  padding-block: 72px 78px;
}

.eyebrow {
  margin: 0 0 20px;
  color: var(--violet);
  font-size: 0.75rem;
  font-weight: 850;
  letter-spacing: 0;
  text-transform: uppercase;
}

.hero h1,
.section h2,
.open-section h2,
.video-copy h3,
.mode-copy h3 {
  margin: 0;
  font-family: "Iowan Old Style", Baskerville, Georgia, "Times New Roman", serif;
  font-weight: 500;
  letter-spacing: 0;
}

.hero h1 {
  max-width: 11ch;
  font-size: clamp(4rem, 6.4vw, 6.9rem);
  line-height: 0.94;
}

.hero-summary {
  max-width: 50ch;
  margin: 34px 0 0;
  color: #504b51;
  font-size: 1.08rem;
  line-height: 1.65;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 30px;
}

.trust-line {
  margin: 28px 0 0;
  color: var(--muted);
  font-size: 0.78rem;
  line-height: 1.5;
}

.hero-product {
  display: grid;
  justify-items: center;
  gap: 20px;
}

.device-crop {
  position: relative;
  overflow: hidden;
  aspect-ratio: 0.5;
  background: #f8f5ee;
  box-shadow: 0 26px 50px rgba(36, 33, 38, 0.18);
}

.device-crop img {
  width: 138.4%;
  max-width: none;
  height: auto;
  position: absolute;
  top: -1.2%;
  left: -19.2%;
  display: block;
}

.hero-device {
  width: min(100%, 338px);
  border-radius: 62px;
}

.segment-status {
  width: min(100%, 292px);
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
}

.segment-status span {
  height: 4px;
  background: #d5cec2;
}

.segment-status .is-ready {
  background: var(--violet);
}

.segment-status .is-building {
  position: relative;
  overflow: hidden;
}

.segment-status .is-building::after {
  content: "";
  width: 55%;
  height: 100%;
  position: absolute;
  inset: 0 auto 0 0;
  background: var(--violet);
  animation: segment-build 2.6s ease-in-out infinite;
}

.hero-pipeline {
  margin: 0;
  padding: 0;
  list-style: none;
  border-top: 1px solid var(--line);
}

.hero-pipeline li {
  min-height: 108px;
  display: grid;
  grid-template-columns: 34px 1fr;
  gap: 10px;
  align-content: center;
  border-bottom: 1px solid var(--line);
}

.hero-pipeline span,
.steps > li > span,
.trust-list article > span {
  color: var(--violet);
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 0.72rem;
}

.hero-pipeline strong,
.steps h3,
.trust-list h3 {
  color: var(--ink);
  font-family: "Iowan Old Style", Baskerville, Georgia, "Times New Roman", serif;
  font-size: 1.04rem;
  font-weight: 600;
}

.hero-pipeline p {
  margin: 6px 0 0;
  color: var(--muted);
  font-size: 0.78rem;
  line-height: 1.45;
}

.section {
  padding-block: 112px;
}

.section-heading {
  max-width: 680px;
}

.section h2,
.open-section h2 {
  font-size: clamp(2.9rem, 5vw, 5.1rem);
  line-height: 1;
}

.section-heading > p:last-child,
.trust-heading > p:last-child,
.modes-heading > p:last-child {
  max-width: 58ch;
  margin: 24px 0 0;
  color: var(--muted);
  font-size: 1.02rem;
  line-height: 1.65;
}

.how-section {
  border-top: 1px solid var(--line);
}

.steps {
  margin: 72px 0 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  list-style: none;
  border-top: 1px solid var(--line);
}

.steps li {
  min-height: 230px;
  padding: 28px 34px 30px 0;
  border-bottom: 1px solid var(--line);
}

.steps li + li {
  padding-left: 34px;
  border-left: 1px solid var(--line);
}

.steps h3 {
  margin: 52px 0 10px;
  font-size: 1.65rem;
}

.steps p {
  max-width: 30ch;
  margin: 0;
  color: var(--muted);
  line-height: 1.6;
}

.video-row {
  margin-top: 86px;
  display: grid;
  grid-template-columns: 0.72fr 1.28fr;
  align-items: center;
  gap: 78px;
}

.video-copy h3 {
  font-size: clamp(2rem, 3vw, 3.2rem);
  line-height: 1.04;
}

.video-copy > p:last-child {
  margin: 24px 0 0;
  color: var(--muted);
  line-height: 1.65;
}

.video-frame {
  aspect-ratio: 16 / 9;
  overflow: hidden;
  background: #27232a;
  box-shadow: 0 22px 45px rgba(36, 33, 38, 0.14);
}

.video-frame iframe {
  width: 100%;
  height: 100%;
  display: block;
  border: 0;
}

.architecture-section {
  width: 100%;
  max-width: none;
  padding-inline: max(24px, calc((100vw - 1240px) / 2));
  color: #f8f4eb;
  background: #262328;
}

.architecture-copy {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(280px, 0.55fr);
  gap: 54px;
  align-items: end;
}

.architecture-copy .eyebrow {
  grid-column: 1 / -1;
  margin-bottom: -24px;
  color: #cbb9e7;
}

.architecture-copy h2 {
  max-width: 10ch;
}

.architecture-lede {
  margin: 0 0 8px;
  color: #ddd6cc;
  font-family: "Iowan Old Style", Baskerville, Georgia, "Times New Roman", serif;
  font-size: 1.42rem;
  line-height: 1.45;
}

.pipeline-comparison {
  margin-top: 74px;
  display: grid;
  grid-template-columns: 0.72fr 1.28fr;
  gap: 20px;
}

.pipeline-comparison article {
  min-height: 450px;
  padding: 34px;
  border: 1px solid #4f4a51;
}

.pipeline-label {
  margin: 0;
  color: #cbb9e7;
  font-size: 0.74rem;
  font-weight: 850;
  text-transform: uppercase;
}

.ocr-pipeline ol {
  margin: 58px 0 0;
  padding: 0;
  list-style: none;
}

.ocr-pipeline li {
  min-height: 72px;
  display: grid;
  align-items: center;
  border-bottom: 1px solid #4f4a51;
  color: #d9d3ca;
  font-family: "Iowan Old Style", Baskerville, Georgia, "Times New Roman", serif;
  font-size: 1.35rem;
}

.ocr-pipeline li::after {
  content: "↓";
  justify-self: end;
  color: #827c84;
}

.ocr-pipeline li:last-child::after {
  content: "";
}

.pipeline-note {
  margin: 36px 0 0;
  color: #aaa4ab;
  font-size: 0.82rem;
  line-height: 1.55;
}

.openread-pipeline {
  display: grid;
  grid-template-columns: 1fr;
  align-items: stretch;
  gap: 22px;
}

.pipeline-entry,
.pipeline-output {
  color: #e3ddd4;
  font-family: "Iowan Old Style", Baskerville, Georgia, "Times New Roman", serif;
  font-size: 1.28rem;
  line-height: 1.3;
}

.pipeline-entry::after,
.story-plan::after {
  content: "↓";
  display: block;
  margin-top: 16px;
  color: #8d8790;
}

.story-plan {
  padding: 28px;
  border: 1px solid #8c7ca4;
  background: #302a36;
}

.story-plan strong {
  display: block;
  margin-bottom: 22px;
  color: #fff;
  font-family: "Iowan Old Style", Baskerville, Georgia, "Times New Roman", serif;
  font-size: 1.45rem;
}

.story-plan ul {
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px 24px;
  list-style: none;
}

.story-plan li {
  color: #cfc8d1;
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 0.78rem;
}

.architecture-footnote {
  max-width: 86ch;
  margin: 42px 0 0 auto;
  color: #aaa4ab;
  font-size: 0.86rem;
  line-height: 1.6;
}

.modes-heading {
  margin-bottom: 68px;
}

.mode-panels {
  display: grid;
  gap: 28px;
}

.mode-panel {
  min-height: 660px;
  display: grid;
  grid-template-columns: 1fr 0.76fr;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 6px;
  background: var(--paper-light);
}

.mode-panel.reverse {
  grid-template-columns: 0.76fr 1fr;
}

.mode-panel.reverse .mode-copy {
  grid-column: 2;
}

.mode-panel.reverse .mode-visual {
  grid-column: 1;
  grid-row: 1;
}

.mode-copy {
  padding: clamp(42px, 6vw, 84px);
  align-self: center;
}

.mode-copy > span {
  color: var(--violet);
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 0.72rem;
  font-weight: 700;
}

.mode-copy h3 {
  max-width: 13ch;
  margin-top: 26px;
  font-size: clamp(2.4rem, 4vw, 4.2rem);
  line-height: 1.02;
}

.mode-copy > p {
  max-width: 53ch;
  margin: 28px 0 0;
  color: var(--muted);
  line-height: 1.65;
}

.mode-copy ul {
  margin: 30px 0 0;
  padding: 0;
  list-style: none;
  border-top: 1px solid var(--line);
}

.mode-copy li {
  padding: 13px 0;
  border-bottom: 1px solid var(--line);
  color: #49444b;
  font-size: 0.86rem;
  line-height: 1.4;
}

.mode-visual {
  min-height: 660px;
  display: grid;
  place-items: center;
  padding: 48px 30px 0;
  overflow: hidden;
  background: #e7e0d4;
}

.mode-device {
  width: min(100%, 318px);
  align-self: end;
  border-radius: 58px 58px 0 0;
  box-shadow: 0 22px 45px rgba(36, 33, 38, 0.18);
}

.trust-section {
  border-top: 1px solid var(--line);
}

.trust-list {
  margin-top: 72px;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  border-top: 1px solid var(--line);
}

.trust-list article {
  min-height: 220px;
  padding: 30px 34px 32px 0;
  border-bottom: 1px solid var(--line);
}

.trust-list article:nth-child(even) {
  padding-left: 34px;
  border-left: 1px solid var(--line);
}

.trust-list h3 {
  margin: 56px 0 12px;
  font-size: 1.55rem;
}

.trust-list p {
  max-width: 46ch;
  margin: 0;
  color: var(--muted);
  line-height: 1.6;
}

.provider-note {
  max-width: 82ch;
  margin: 34px 0 0;
  color: var(--muted);
  font-size: 0.78rem;
  line-height: 1.55;
}

.open-section {
  min-height: 480px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: 70px;
  padding-block: 94px;
  border-top: 1px solid var(--line);
}

.open-section > div:first-child {
  max-width: 790px;
}

.open-section > div > p:not(.eyebrow):not(.stack-line) {
  max-width: 58ch;
  margin: 26px 0 0;
  color: var(--muted);
  line-height: 1.65;
}

.stack-line {
  margin: 32px 0 0;
  color: var(--violet);
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 0.85rem;
  font-weight: 700;
}

.open-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 12px;
}

.site-footer {
  min-height: 110px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 0.76rem;
}

.site-footer p {
  margin: 0;
}

@keyframes segment-build {
  0%,
  18% {
    width: 18%;
  }
  72%,
  100% {
    width: 100%;
  }
}

@media (max-width: 1050px) {
  .hero {
    grid-template-columns: minmax(0, 1fr) minmax(280px, 0.72fr);
  }

  .hero-pipeline {
    grid-column: 1 / -1;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
  }

  .hero-pipeline li {
    padding: 0 20px;
  }

  .hero-pipeline li + li {
    border-left: 1px solid var(--line);
  }

}

@media (max-width: 800px) {
  .site-nav,
  .hero,
  .section,
  .open-section,
  .site-footer {
    width: min(100% - 32px, 680px);
  }

  .site-nav {
    min-height: auto;
    grid-template-columns: 1fr auto;
    padding-block: 18px;
  }

  .nav-links {
    grid-column: 1 / -1;
    grid-row: 2;
    width: 100%;
    justify-content: space-between;
    gap: 14px;
    padding-top: 15px;
    border-top: 1px solid var(--line);
  }

  .nav-links a {
    font-size: 0.74rem;
  }

  .nav-reader {
    min-height: 40px;
  }

  .hero {
    min-height: auto;
    grid-template-columns: 1fr;
    gap: 54px;
    padding-block: 70px;
  }

  .hero h1 {
    font-size: clamp(3.8rem, 16vw, 5.8rem);
  }

  .hero-summary {
    font-size: 1rem;
  }

  .hero-device {
    width: min(82vw, 360px);
  }

  .hero-pipeline {
    grid-column: auto;
    grid-template-columns: 1fr;
  }

  .hero-pipeline li {
    padding: 0;
  }

  .hero-pipeline li + li {
    border-left: 0;
  }

  .section {
    padding-block: 84px;
  }

  .steps,
  .video-row,
  .architecture-copy,
  .pipeline-comparison,
  .mode-panel,
  .mode-panel.reverse,
  .trust-list,
  .open-section {
    grid-template-columns: 1fr;
  }

  .steps li,
  .steps li + li {
    min-height: 190px;
    padding: 25px 0;
    border-left: 0;
  }

  .steps h3 {
    margin-top: 42px;
  }

  .video-row {
    gap: 38px;
    margin-top: 66px;
  }

  .architecture-section {
    width: 100%;
    padding-inline: 16px;
  }

  .architecture-copy .eyebrow {
    grid-column: auto;
    margin-bottom: 0;
  }

  .architecture-lede {
    margin-top: 22px;
  }

  .pipeline-comparison article {
    min-height: auto;
    padding: 26px;
  }

  .openread-pipeline {
    margin-top: 0;
  }

  .mode-panel.reverse .mode-copy,
  .mode-panel.reverse .mode-visual {
    grid-column: auto;
    grid-row: auto;
  }

  .mode-copy {
    padding: 42px 26px;
  }

  .mode-visual {
    min-height: 590px;
    padding-inline: 22px;
  }

  .mode-device {
    width: min(76vw, 300px);
  }

  .trust-list article,
  .trust-list article:nth-child(even) {
    min-height: 190px;
    padding: 26px 0;
    border-left: 0;
  }

  .open-section {
    min-height: 520px;
    gap: 42px;
  }

  .open-actions {
    justify-content: flex-start;
  }

  .site-footer {
    min-height: 140px;
    align-items: flex-start;
    justify-content: center;
    flex-direction: column;
  }
}

@media (max-width: 420px) {
  .site-nav,
  .hero,
  .section,
  .open-section,
  .site-footer {
    width: calc(100% - 28px);
  }

  .site-nav {
    min-height: 68px;
    grid-template-columns: 1fr auto;
    padding-block: 12px;
  }

  .nav-links {
    display: none;
  }

  .nav-reader {
    padding-inline: 14px;
  }

  .hero {
    gap: 40px;
    padding-block: 44px 58px;
  }

  .hero h1 {
    font-size: clamp(3rem, 14vw, 3.5rem);
  }

  .hero-summary {
    margin-top: 24px;
    line-height: 1.55;
  }

  .hero-actions {
    display: flex;
    flex-wrap: nowrap;
    margin-top: 24px;
  }

  .hero-actions > * {
    flex: 1 1 50%;
    padding-inline: 12px;
  }

  .trust-line {
    margin-top: 18px;
  }

  .open-actions {
    display: grid;
    grid-template-columns: 1fr;
  }

  .hero-device {
    border-radius: 52px;
  }

  .section h2,
  .open-section h2 {
    font-size: clamp(2.55rem, 13vw, 3.7rem);
  }

  .story-plan ul {
    grid-template-columns: 1fr;
  }
}

@media (prefers-reduced-motion: reduce) {
  .segment-status .is-building::after {
    width: 65%;
    animation: none;
  }
}
</style>
