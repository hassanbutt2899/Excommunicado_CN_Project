<script setup>
import {reactive,ref,computed,watch,onMounted} from 'vue';
import {useRouter} from 'vue-router';
import {UserRound,Mail,BadgeCheck,KeyRound,ShieldCheck,LogOut,Save,Clock,Cookie,Lock} from '@lucide/vue';
import PageHead from '../components/PageHead.vue';
import ErrorBar from '../components/ErrorBar.vue';
import Skeleton from '../components/Skeleton.vue';
import WalletCard from '../components/WalletCard.vue';
import {auth,call,toast,signOut,roleLabel} from '../store.js';
import {initial} from '../format.js';
const router=useRouter();
const customer=computed(()=>auth.user?.role==='user');
const profile=reactive({name:'',email:'',phone:''}),wallet=ref({});
const loading=ref(true),error=ref(''),saving=ref(false),changing=ref(false),leaving=ref(false);
const passwords=reactive({old_password:'',new_password:'',confirm:''}),passwordError=ref('');
async function load(){
  loading.value=true;error.value='';
  try{
    const [p,w]=await Promise.all([call('/auth/profile'),customer.value?call('/wallets/'):{}]);
    Object.assign(profile,p,{phone:p.phone||''});wallet.value=w;
  }catch(e){error.value=e.message}
  loading.value=false;
}
onMounted(load);
async function save(){
  saving.value=true;
  try{const p=await call('/auth/profile','PATCH',{name:profile.name,phone:profile.phone});auth.user.name=p.name;toast('Profile updated.')}
  catch(e){toast(e.message,'error')}finally{saving.value=false}
}
watch(passwords,()=>passwordError.value='');
async function changePassword(){
  if(passwords.new_password!==passwords.confirm){passwordError.value='New passwords do not match.';return}
  changing.value=true;
  try{
    await call('/auth/password','PATCH',{old_password:passwords.old_password,new_password:passwords.new_password});
    auth.user=null;await router.push('/login');toast('Password changed. Sign in again.');
  }catch(e){passwordError.value=e.message}finally{changing.value=false}
}
async function logout(){
  leaving.value=true;
  if(await signOut()){await router.push('/login');toast('Signed out.')}
  leaving.value=false;
}
</script>
<template>
<div>
  <PageHead kicker="ACCOUNT / SECURITY" title="Settings" text="Your profile, security and connected wallet."/>
  <ErrorBar :message="error" @retry="load"/>
  <div class="grid">
    <section class="panel">
      <h2><UserRound :size="18"/> Profile information</h2>
      <Skeleton v-if="loading"/>
      <template v-else>
        <div class="asset"><span class="avatar big">{{initial(profile.name)}}</span><div><b>{{profile.name}}</b><small>{{profile.email}}</small></div><span class="tag">{{roleLabel(auth.user?.role)}}</span></div>
        <dl class="facts"><dt><Mail :size="15"/> Email address</dt><dd>{{profile.email}}</dd><dt><BadgeCheck :size="15"/> Account role</dt><dd>{{roleLabel(auth.user?.role)}}</dd></dl>
        <form @submit.prevent="save"><label>Full name<input v-model="profile.name" required maxlength="100"></label><label>Phone number<input v-model="profile.phone" type="tel" required></label><button class="center" :disabled="saving"><Save :size="16"/> {{saving?'Saving…':'Save profile'}}</button></form>
      </template>
    </section>
    <section class="panel">
      <h2><KeyRound :size="18"/> Change password</h2>
      <p class="muted">All your sessions end after a password change.</p>
      <form @submit.prevent="changePassword">
        <label>Current password<input v-model="passwords.old_password" type="password" autocomplete="current-password" required></label>
        <label>New password<input v-model="passwords.new_password" type="password" autocomplete="new-password" minlength="8" required></label>
        <label>Confirm new password<input v-model="passwords.confirm" type="password" autocomplete="new-password" minlength="8" required></label>
        <p v-if="passwordError" class="formerror" role="alert">{{passwordError}}</p>
        <button class="center" :disabled="changing"><Lock :size="16"/> {{changing?'Updating…':'Update password'}}</button>
      </form>
    </section>
  </div>
  <template v-if="customer"><div class="kicker sectiontitle">CONNECTED DEMO WALLETS</div><WalletCard :wallet="wallet" @changed="load"/></template>
  <div class="grid">
    <section class="panel">
      <h2><ShieldCheck :size="18"/> Security information</h2>
      <dl class="facts">
        <dt><Clock :size="15"/> Session length</dt><dd>20 minutes, then sign in again</dd>
        <dt><Cookie :size="15"/> Session cookie</dt><dd>HttpOnly · SameSite strict</dd>
        <dt><Lock :size="15"/> Stored data</dt><dd>Passwords hashed with bcrypt · phone number encrypted</dd>
      </dl>
    </section>
    <section class="panel signout">
      <h2><LogOut :size="18"/> Sign out</h2>
      <p class="muted">Ends this session on the server and clears the authentication cookie.</p>
      <button class="danger center wide" :disabled="leaving" @click="logout"><LogOut :size="18"/> {{leaving?'Signing out…':'Logout'}}</button>
    </section>
  </div>
</div>
</template>
