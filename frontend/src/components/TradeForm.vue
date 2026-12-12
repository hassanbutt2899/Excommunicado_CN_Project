<script setup>
import {reactive,ref,computed} from 'vue';
import {ArrowDownToLine,ArrowUpFromLine,ArrowLeftRight,ShoppingCart} from '@lucide/vue';
import {call,toast} from '../store.js';
const props=defineProps({coins:Array,connected:Boolean});
const emit=defineEmits(['saved']);
const kinds=[['deposit',ArrowDownToLine],['withdraw',ArrowUpFromLine],['convert',ArrowLeftRight],['buy',ShoppingCart]];
const form=reactive({kind:'deposit',crypto_id:'',from_crypto_id:'',to_crypto_id:'',amount:''});
const busy=ref(false);
const transfer=computed(()=>['deposit','withdraw'].includes(form.kind));
async function submit(){
  busy.value=true;
  try{
    const body=transfer.value?{crypto_id:Number(form.crypto_id),amount:form.amount}:{from_crypto_id:Number(form.from_crypto_id),to_crypto_id:Number(form.to_crypto_id),amount:form.amount};
    const result=await call('/transactions/'+form.kind,'POST',body);
    form.amount='';toast('Transaction #'+result.transaction_id+' saved.');emit('saved');
  }catch(e){toast(e.message,'error')}finally{busy.value=false}
}
</script>
<template>
<section class="panel">
  <div class="sectionhead"><div><h2>Quick transaction</h2><p class="muted">Move or exchange simulated assets</p></div><span class="tag">SIMULATED</span></div>
  <div class="tabs"><button v-for="[k,icon] in kinds" :key="k" type="button" :class="{active:form.kind===k}" @click="form.kind=k"><component :is="icon" :size="14"/>{{k}}</button></div>
  <form @submit.prevent="submit">
    <label v-if="transfer">Asset<select v-model="form.crypto_id" required><option disabled value="">Choose asset</option><option v-for="c in coins" :key="c.crypto_id" :value="c.crypto_id">{{c.symbol}} — {{c.name}}</option></select></label>
    <template v-else>
      <label>From asset<select v-model="form.from_crypto_id" required><option disabled value="">Choose asset</option><option v-for="c in coins" :key="c.crypto_id" :value="c.crypto_id">{{c.symbol}} — {{c.name}}</option></select></label>
      <label>To asset<select v-model="form.to_crypto_id" required><option disabled value="">Choose asset</option><option v-for="c in coins" :key="c.crypto_id" :value="c.crypto_id">{{c.symbol}} — {{c.name}}</option></select></label>
    </template>
    <label>Amount<input v-model="form.amount" inputmode="decimal" pattern="[0-9]+(\.[0-9]{1,12})?" required placeholder="0.00"></label>
    <button :disabled="busy||!connected">{{busy?'Processing…':'Submit '+form.kind}}</button>
  </form>
  <p class="hint">{{connected?'Buy uses simulated USDT.':'Connect your demo wallet to enable transactions.'}}</p>
</section>
</template>
