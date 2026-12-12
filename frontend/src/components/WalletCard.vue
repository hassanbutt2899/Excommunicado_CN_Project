<script setup>
import {ref,computed} from 'vue';
import {WalletCards,Link2,Unlink,Copy} from '@lucide/vue';
import Modal from './Modal.vue';
import WalletModal from './WalletModal.vue';
import {call,toast} from '../store.js';
import {walletLabels} from '../format.js';
const props=defineProps({wallet:Object,loading:Boolean});
const emit=defineEmits(['changed']);
const open=ref(false),confirming=ref(false),busy=ref(false);
// Re-read after the modal closes, so new labels show immediately.
const labels=computed(()=>{open.value;return walletLabels(props.wallet?.demo_wallet_code)});
async function disconnect(){
  busy.value=true;
  try{await call('/wallets/disconnect','PATCH');toast('Wallet disconnected.');confirming.value=false;emit('changed')}
  catch(e){toast(e.message,'error')}finally{busy.value=false}
}
async function copy(){
  try{await navigator.clipboard.writeText(props.wallet.demo_wallet_code);toast('Demo address copied.')}
  catch{toast('Copy is not available in this browser context.','error')}
}
</script>
<template>
<section class="panel walletcard" :class="{live:wallet?.is_connected}">
  <div v-if="!wallet?.demo_wallet_code" class="skeleton"><i></i><i></i><i></i></div>
  <template v-else>
    <span class="walleticon"><WalletCards :size="26"/></span>
    <div class="walletinfo">
      <div class="kicker">{{wallet.is_connected?'CONNECTED DEMO WALLET':'DEMO WALLET · NOT CONNECTED'}}</div>
      <h2>{{wallet.is_connected?(labels.wallet_name||'Demo wallet'):'Connect your demo wallet'}}</h2>
      <p v-if="wallet.is_connected" class="muted"><span class="tag">{{labels.network?labels.network+' · simulated':'Network not set'}}</span></p>
      <p v-else class="muted">Connect to deposit, withdraw and trade simulated assets.</p>
      <p v-if="wallet.is_connected" class="mono address">{{wallet.demo_wallet_code}} <button class="iconbtn" aria-label="Copy address" @click="copy"><Copy :size="14"/></button></p>
    </div>
    <div class="walletactions">
      <button v-if="!wallet.is_connected" class="connect" @click="open=true"><Link2 :size="18"/> Connect Demo Wallet</button>
      <button v-else class="ghost" @click="confirming=true"><Unlink :size="16"/> Disconnect</button>
    </div>
  </template>
  <WalletModal v-if="open" :wallet="wallet" @close="open=false" @connected="emit('changed')"/>
  <Modal v-if="confirming" title="Disconnect wallet?" subtitle="Your balances and history are kept. Trading pauses until you reconnect." @close="confirming=false">
    <div class="actions"><button class="ghost" @click="confirming=false">Cancel</button><button class="danger" :disabled="busy" @click="disconnect">Disconnect</button></div>
  </Modal>
</section>
</template>
