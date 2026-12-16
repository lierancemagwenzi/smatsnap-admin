<script setup>
// /terms and /privacy — generated from the Word documents in ../terms by scripts/legal-from-docx.py
// (re-run it whenever the documents change). The app links here too.
import { computed } from 'vue';
import BrandMark from '../components/BrandMark.vue';
import terms from '../legal/terms.json';
import privacy from '../legal/privacy.json';

const props = defineProps({ doc: { type: String, required: true } });
const DOCS = { terms, privacy };
const page = computed(() => DOCS[props.doc] || terms);
const other = computed(() => (props.doc === 'privacy'
  ? { to: '/terms', label: 'Terms and Conditions' }
  : { to: '/privacy', label: 'Privacy Policy' }));
const year = new Date().getFullYear();
</script>

<template>
  <div class="legal">
    <header class="nav">
      <div class="wrap nav-inner">
        <RouterLink to="/" class="brand-link" aria-label="creaMob home"><BrandMark :size="30" /></RouterLink>
        <span class="spacer" />
        <RouterLink :to="other.to" class="small muted">{{ other.label }}</RouterLink>
      </div>
    </header>

    <main class="wrap doc">
      <h1>{{ page.title }}</h1>

      <nav class="toc card" aria-label="Contents">
        <strong class="small">Contents</strong>
        <ol>
          <li v-for="(s, i) in page.sections" :key="i"><a :href="`#section-${i + 1}`">{{ s.title }}</a></li>
        </ol>
      </nav>

      <section v-for="(s, i) in page.sections" :id="`section-${i + 1}`" :key="i">
        <h2><span class="n">{{ i + 1 }}.</span> {{ s.title }}</h2>
        <div v-for="(c, j) in s.clauses" :id="`clause-${i + 1}-${j + 1}`" :key="j" class="clause">
          <span class="n">{{ i + 1 }}.{{ j + 1 }}</span>
          <div>
            <!-- Content comes only from our own documents (escaped text, <strong>, links to our own site), generated at build time. -->
            <p v-html="c.html" />
            <ol v-if="c.items.length" class="items" type="i">
              <li v-for="(item, k) in c.items" :key="k" v-html="item" />
            </ol>
          </div>
        </div>
      </section>
    </main>

    <footer class="footer">
      <div class="wrap row wrap">
        <span class="muted small">© {{ year }} Smatech Group. All rights reserved.</span>
        <span class="spacer" />
        <RouterLink to="/terms" class="small muted">Terms</RouterLink>
        <RouterLink to="/privacy" class="small muted">Privacy</RouterLink>
        <RouterLink to="/delete-account" class="small muted">Delete account</RouterLink>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.wrap { max-width: 820px; margin: 0 auto; padding: 0 24px; }
.nav { position: sticky; top: 0; z-index: 20; background: color-mix(in srgb, var(--bg) 85%, transparent); backdrop-filter: blur(12px); border-bottom: 1px solid var(--border); }
.nav-inner { display: flex; align-items: center; gap: 16px; height: 64px; }
.nav a { text-decoration: none; }
.doc { padding: 48px 24px 72px; }
h1 { font-size: clamp(30px, 4.5vw, 44px); font-weight: 800; letter-spacing: -0.03em; margin-bottom: 28px; }
.toc { padding: 20px 24px; margin-bottom: 40px; }
.toc ol { margin: 10px 0 0; padding-left: 20px; display: grid; gap: 6px; }
.toc a { color: var(--text); text-decoration: none; }
.toc a:hover { color: var(--brand-2); }
section { scroll-margin-top: 80px; margin-bottom: 36px; }
h2 { font-size: 21px; font-weight: 800; letter-spacing: -0.01em; margin-bottom: 14px; }
.clause { display: grid; grid-template-columns: 44px 1fr; gap: 4px; margin-bottom: 14px; scroll-margin-top: 80px; line-height: 1.65; }
.clause:target { background: var(--info-bg); border-radius: 10px; }
.n { color: var(--brand-2); font-weight: 700; font-variant-numeric: tabular-nums; }
.clause p { margin: 0; }
.items { margin: 8px 0 0; padding-left: 26px; display: grid; gap: 6px; }
.footer { padding: 28px 0 36px; border-top: 1px solid var(--border); }
.footer .row { gap: 16px; }
.footer a { text-decoration: none; }
@media (max-width: 560px) {
  .wrap, .doc { padding-left: 16px; padding-right: 16px; }
  .clause { grid-template-columns: 38px 1fr; }
}
</style>
