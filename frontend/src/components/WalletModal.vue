<script setup>
import {reactive,ref} from 'vue';
import {Link2,ShieldAlert} from '@lucide/vue';
import Modal from './Modal.vue';
import {call,toast} from '../store.js';
import {walletLabels,saveWalletLabels} from '../format.js';
const props=defineProps({wallet:{type:Object,required:true}});
const emit=defineEmits(['close','connected']);
const networks=['Ethereum','Bitcoin','BNB Chain','Solana','Polygon'];
const saved=walletLabels(props.wallet.demo_wallet_code);
const form=reactive({wallet_name:saved.wallet_name||'My demo wallet',network:saved.network||'Ethereum'});
const busy=ref(false),error=ref('');
async function submit(){
  busy.value=true;error.value='';
  try{
    await call('/wallets/connect','POST',{demo_wallet_code:props.wallet.demo_wallet_code});
    saveWalletLabels(props.wallet.demo_wallet_code,{...form});
    toast('Demo wallet connected.');emit('connected');emit('close');
  }catch(e){error.value=e.message}finally{busy.value=false}
}
</script>
<template>
<Modal title="Connect demo wallet" subtitle="A simulated wallet. No real funds or blockchain." @close="emit('close')">
  <form @submit.prevent="submit">
    <label>Wallet name<input v-model="form.wallet_name" required maxlength="32" pattern="[A-Za-z0-9 _'\-]+" title="Letters, numbers, spaces, - _ '"></label>
    <label>Demo wallet address (assigned to your account)<input :value="wallet.demo_wallet_code" class="mono" readonly></label>
    <label>Blockchain network<select v-model="form.network"><option v-for="n in networks" :key="n" :value="n">{{n}} (simulated)</option></select></label>
    <p class="muted">The name and network are labels saved in this browser only.</p>
    <p class="warn"><ShieldAlert :size="18"/> Never enter a private key or recovery phrase. This app will never ask for one.</p>
    <p v-if="error" class="formerror" role="alert">{{error}}</p>
    <button class="center" :disabled="busy"><Link2 :size="17"/> {{busy?'Connecting…':'Connect wallet'}}</button>
  </form>
</Modal>
</template>
