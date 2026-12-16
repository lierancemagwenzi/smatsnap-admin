<script setup>
// /delete-account — public page (no sign-in) where anyone can delete their creaMob account by
// confirming a code sent to its email. Linked from the App Store and Google Play listings.
// Steps: email → verify the emailed code → confirm deletion.
// API: POST /account-deletion/request {email} → /verify {email, otp} → {deletion_token}
//      → /confirm (Bearer deletion_token).
import { ref, onBeforeUnmount } from 'vue';
import { request } from '../studio/http';
import AuthShell from '../components/AuthShell.vue';

const step = ref('email'); // email → code → confirm → done
const email = ref('');
const otp = ref('');
const sure = ref(false);
const deletionToken = ref('');
const account = ref(null);
const busy = ref(false);
const error = ref('');
const resendIn = ref(0);
let timer = null;

function countdown(seconds) {
  clearInterval(timer);
  resendIn.value = seconds || 60;
  timer = setInterval(() => { if (--resendIn.value <= 0) clearInterval(timer); }, 1000);
}
onBeforeUnmount(() => clearInterval(timer));

async function sendCode() {
  error.value = '';
  busy.value = true;
  try {
    const body = await request('POST', '/account-deletion/request', { body: { email: email.value.trim() }, auth: false });
    step.value = 'code';
    otp.value = '';
    countdown(body?.resend_in);
  } catch (err) {
    error.value = err.message;
  } finally {
    busy.value = false;
  }
}

async function verifyCode() {
  error.value = '';
  busy.value = true;
  try {
    const body = await request('POST', '/account-deletion/verify', { body: { email: email.value.trim(), otp: otp.value.trim() }, auth: false });
    deletionToken.value = body.deletion_token;
    account.value = body.user || null;
    sure.value = false;
    step.value = 'confirm';
  } catch (err) {
    error.value = err.message;
  } finally {
    busy.value = false;
  }
}

async function confirmDelete() {
  error.value = '';
  busy.value = true;
  try {
    await request('POST', '/account-deletion/confirm', { token: deletionToken.value, auth: false });
    deletionToken.value = '';
    step.value = 'done';
  } catch (err) {
    error.value = err.status === 401 ? 'Your code expired. Please start again.' : err.message;
  } finally {
    busy.value = false;
  }
}

function startOver() {
  step.value = 'email';
  otp.value = '';
  deletionToken.value = '';
  error.value = '';
}
</script>

<template>
  <AuthShell v-if="step === 'email'" title="Delete your account"
             subtitle="Delete your creaMob account and its data. You don’t need the app to do this." sub="Account" wide>
    <form class="stack" @submit.prevent="sendCode">
      <div class="card info stack">
        <strong>What gets deleted</strong>
        <ul>
          <li>Your name, email, password and sign-in sessions</li>
          <li>Your face-search history and matched photos</li>
          <li>For photographers: your uploads, face data and payout account details</li>
        </ul>
        <strong>What we keep</strong>
        <ul>
          <li>Records of payments, with your name and email removed, for six years as tax law requires</li>
          <li>Photos that clients have already paid for, until their download period ends</li>
        </ul>
        <p class="small muted">This can’t be undone. You can delete your account in the app too: Account → Delete account.
          Questions? Email <a href="mailto:info@creamobpicx.com">info@creamobpicx.com</a>.
          See our <RouterLink to="/privacy">Privacy Policy</RouterLink>.</p>
      </div>
      <div v-if="error" class="form-error">{{ error }}</div>
      <div class="field">
        <label for="email">Your account’s email</label>
        <input id="email" v-model="email" class="input" type="email" autocomplete="email" required autofocus />
      </div>
      <button class="btn primary lg" type="submit" :disabled="busy">{{ busy ? 'Sending…' : 'Email me a code' }}</button>
    </form>
  </AuthShell>

  <AuthShell v-else-if="step === 'code'" title="Enter your code"
             :subtitle="`If ${email.trim()} has a creaMob account, we sent it a 6-digit code. It expires in 10 minutes.`" sub="Account">
    <form class="stack" @submit.prevent="verifyCode">
      <div v-if="error" class="form-error">{{ error }}</div>
      <div class="field">
        <label for="otp">Code</label>
        <input id="otp" v-model="otp" class="input" inputmode="numeric" autocomplete="one-time-code"
               maxlength="6" pattern="\d{6}" required autofocus />
      </div>
      <button class="btn primary lg" type="submit" :disabled="busy">{{ busy ? 'Checking…' : 'Verify code' }}</button>
      <div class="row between small">
        <button type="button" class="link muted" @click="startOver">Use a different email</button>
        <button type="button" class="link muted" :disabled="busy || resendIn > 0" @click="sendCode">
          {{ resendIn > 0 ? `Resend in ${resendIn}s` : 'Resend code' }}
        </button>
      </div>
    </form>
  </AuthShell>

  <AuthShell v-else-if="step === 'confirm'" title="Confirm account deletion"
             subtitle="Your email is verified. This is the last step." sub="Account">
    <form class="stack" @submit.prevent="confirmDelete">
      <div class="card info stack">
        <div>
          <strong>{{ account?.name || 'Your account' }}</strong>
          <div class="small muted">{{ account?.email || email.trim() }}{{ account?.user_type === 'creator' ? ' · Photographer' : '' }}</div>
        </div>
        <p class="small">{{ account?.user_type === 'creator'
          ? 'Your uploads, face data and payout account details will be deleted. Photos clients already bought stay available to them until their download period ends.'
          : 'Your profile, face searches and matches will be deleted, and you’ll lose access to photos you bought, so download them first.' }}</p>
      </div>
      <div v-if="error" class="form-error">{{ error }}</div>
      <label class="row check">
        <input v-model="sure" type="checkbox" />
        <span class="small">I understand my account and its data will be deleted permanently.</span>
      </label>
      <button class="btn solid-danger lg" type="submit" :disabled="busy || !sure">{{ busy ? 'Deleting…' : 'Delete my account' }}</button>
      <button type="button" class="link muted small center" :disabled="busy" @click="startOver">Cancel</button>
    </form>
  </AuthShell>

  <AuthShell v-else title="Your account has been deleted"
             subtitle="Your personal data has been removed. If you use the app, you’ll be signed out there too." sub="Account">
    <RouterLink to="/" class="btn lg">Back to creaMob</RouterLink>
  </AuthShell>
</template>

<style scoped>
.info { padding: 16px 18px; gap: 8px; background: var(--surface-2); box-shadow: none; }
.info ul { margin: 0 0 4px; padding-left: 20px; font-size: 14px; }
.info li { margin: 2px 0; }
.check { gap: 10px; align-items: flex-start; }
.check input { margin-top: 3px; }
.between { justify-content: space-between; }
.center { align-self: center; }
.link { background: none; border: 0; padding: 0; cursor: pointer; font: inherit; text-decoration: underline; }
.link:disabled { cursor: default; text-decoration: none; opacity: .7; }
</style>
