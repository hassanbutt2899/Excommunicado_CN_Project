<script setup>
import {ref,watch} from 'vue';
import PageHead from '../../components/PageHead.vue';
import ErrorBar from '../../components/ErrorBar.vue';
import WalletCard from '../../components/WalletCard.vue';
import Balances from '../../components/Balances.vue';
import {useData} from '../../load.js';
import {call,toast} from '../../store.js';
const {coins,wallet,balances,loading,error,reload}=useData({coins:'/crypto/',wallet:'/wallets/',balances:'/wallets/exchange/balances'},{wallet:{}});
const external=ref([]);
// External balances are only readable while connected.
watch(wallet,async w=>{
  if(!w.is_connected){external.value=[];return}
  try{external.value=await call('/wallets/external/balances')}catch(e){toast(e.message,'error')}
});
</script>
<template>
<div>
  <PageHead kicker="ACCOUNT / WALLET" title="Your wallet" text="Connect, review and disconnect your simulated wallet."/>
  <ErrorBar :message="error" @retry="reload"/>
  <WalletCard :wallet="wallet" @changed="reload"/>
  <div class="grid">
    <Balances title="External wallet" text="Funds available to deposit" :rows="external" :coins="coins" :loading="loading" :empty="wallet.is_connected?'No funds in this wallet.':'Connect your wallet to view its balances.'"/>
    <Balances title="Exchange balances" text="Assets held in your account" :rows="balances" :coins="coins" :loading="loading" empty="No funded assets yet."/>
  </div>
</div>
</template>
