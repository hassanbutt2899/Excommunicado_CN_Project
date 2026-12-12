<script setup>
import {ref,reactive} from 'vue';
import {useRouter} from 'vue-router';
import {UserPlus} from '@lucide/vue';
import AuthLayout from './AuthLayout.vue';
import {api} from '../api.js';
import {toast} from '../store.js';
const router=useRouter(),busy=ref(false),error=ref('');
const form=reactive({name:'',email:'',phone:'',password:''});
async function submit(){
  busy.value=true;error.value='';
  try{await api('/auth/register','POST',{...form});toast('Account created. Sign in to continue.');await router.push('/login')}
  catch(e){error.value=e.message}finally{busy.value=false}
}
</script>
<template>
<AuthLayout>
  <div class="kicker">EXCOMMUNICADO / ACCESS</div><h1>Create your account</h1><p class="muted">Public registration creates customer accounts only.</p>
  <form @submit.prevent="submit">
    <label>Full name<input v-model="form.name" required maxlength="100" placeholder="Your name"></label>
    <label>Email address<input v-model="form.email" type="email" required placeholder="you@example.com"></label>
    <label>Phone number<input v-model="form.phone" type="tel" required placeholder="+92 ..."></label>
    <label>Password<input v-model="form.password" type="password" autocomplete="new-password" required minlength="8" placeholder="8+ characters with a letter and a digit"></label>
    <p v-if="error" class="formerror" role="alert">{{error}}</p>
    <button class="center" :disabled="busy"><UserPlus :size="17"/> {{busy?'Please wait…':'Create account'}}</button>
  </form>
  <p class="muted">Already registered? <RouterLink to="/login">Sign in</RouterLink></p>
</AuthLayout>
</template>
