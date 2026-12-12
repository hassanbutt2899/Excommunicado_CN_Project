<script setup>
import {ref,reactive} from 'vue';
import {useRouter} from 'vue-router';
import {UserRound,Briefcase,ShieldCheck,LogIn,Check} from '@lucide/vue';
import AuthLayout from './AuthLayout.vue';
import {auth,signIn,homeFor,roleLabel,toast} from '../store.js';
const router=useRouter();
const portals=[['customer','Customer','Wallet and trading',UserRound],['employee','Employee','Customer service',Briefcase],['admin','Administrator','Platform control',ShieldCheck]];
const portal=ref('customer'),busy=ref(false),error=ref('');
const form=reactive({email:'',password:''});
async function submit(){
  busy.value=true;error.value='';
  try{const me=await signIn(form.email,form.password,portal.value);form.password='';await router.push(homeFor(me.role));toast(`Signed in as ${roleLabel(me.role)}.`)}
  catch(e){error.value=e.message}finally{busy.value=false}
}
</script>
<template>
<AuthLayout>
  <div class="kicker">EXCOMMUNICADO / ACCESS</div><h1>Welcome back</h1><p class="muted">Choose your portal, then sign in.</p>
  <div v-if="auth.offline" class="alert error" role="alert">{{auth.offline}}</div>
  <div class="portals" role="radiogroup" aria-label="Login portal">
    <button v-for="[key,label,text,icon] in portals" :key="key" type="button" role="radio" :aria-checked="portal===key" :data-portal="key" :class="{active:portal===key}" @click="portal=key;error=''">
      <Check v-if="portal===key" class="tick" :size="13"/><component :is="icon" :size="23"/><b>{{label}}</b><small>{{text}}</small>
    </button>
  </div>
  <form @submit.prevent="submit">
    <label>Email address<input v-model="form.email" type="email" required autocomplete="username" placeholder="you@example.com"></label>
    <label>Password<input v-model="form.password" type="password" required autocomplete="current-password" placeholder="Enter password"></label>
    <p v-if="error" class="formerror" role="alert">{{error}}</p>
    <button class="center" :disabled="busy"><LogIn :size="17"/> {{busy?'Please wait…':'Sign in as '+portals.find(p=>p[0]===portal)[1]}}</button>
  </form>
  <p v-if="portal==='customer'" class="muted">New to Excommunicado? <RouterLink to="/register">Create account</RouterLink></p>
  <p v-else class="muted">Staff accounts are created by an administrator.</p>
</AuthLayout>
</template>
