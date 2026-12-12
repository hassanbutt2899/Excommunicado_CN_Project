<script setup>
import {ref,reactive,computed} from 'vue';
import {Pencil,Search} from '@lucide/vue';
import PageHead from '../../components/PageHead.vue';
import ErrorBar from '../../components/ErrorBar.vue';
import Skeleton from '../../components/Skeleton.vue';
import Modal from '../../components/Modal.vue';
import {useData} from '../../load.js';
import {call,toast} from '../../store.js';
import {usd,qty} from '../../format.js';
const {coins,inventory,loading,error,reload}=useData({coins:'/crypto/',inventory:'/inventory/'});
const search=ref(''),editing=ref(null),busy=ref(false),formError=ref('');
const form=reactive({price:'',amount:''});
const stock=id=>inventory.value.find(i=>i.crypto_id===id)?.amount??'0';
const filtered=computed(()=>coins.value.filter(c=>`${c.symbol} ${c.name}`.toLowerCase().includes(search.value.toLowerCase())));
// Only trailing zeros are trimmed for editing; Intl formats decimal strings without float rounding.
const plain=v=>new Intl.NumberFormat('en-US',{maximumFractionDigits:12,useGrouping:false}).format(v);
let original={};
function edit(c){form.price=plain(c.price_usd);form.amount=plain(stock(c.crypto_id));original={...form};formError.value='';editing.value=c}
async function save(){
  busy.value=true;formError.value='';
  const id=editing.value.crypto_id;
  try{
    if(form.price!==original.price){await call(`/crypto/${id}/prices`,'POST',{price:form.price});original.price=form.price}
    if(form.amount!==original.amount){await call(`/inventory/${id}`,'PATCH',{amount:form.amount});original.amount=form.amount}
    toast(`${editing.value.symbol} updated.`);editing.value=null;await reload();
  }catch(e){formError.value=e.message}finally{busy.value=false}
}
</script>
<template>
<div>
  <PageHead kicker="ADMINISTRATION / MARKET" title="Prices and inventory" text="Changes apply to new trades and are written to the audit log."/>
  <ErrorBar :message="error" @retry="reload"/>
  <div class="panel">
    <div class="filters"><span class="searchbox"><Search :size="16"/><input v-model="search" placeholder="Search assets…" aria-label="Search assets"></span></div>
    <Skeleton v-if="loading&&!coins.length" :rows="6"/>
    <div v-else class="scroll"><table><thead><tr><th>Asset</th><th>Symbol</th><th>Price (USD)</th><th>Exchange inventory</th><th></th></tr></thead><tbody><tr v-for="c in filtered" :key="c.crypto_id"><td><span class="coin inline">{{c.symbol[0]}}</span> {{c.name}}</td><td>{{c.symbol}}</td><td>{{c.price_usd==null?'—':usd(Number(c.price_usd))}}</td><td>{{qty(stock(c.crypto_id))}}</td><td class="right"><button class="ghost small" @click="edit(c)"><Pencil :size="14"/> Edit</button></td></tr></tbody></table></div>
  </div>
  <Modal v-if="editing" :title="`Edit ${editing.symbol}`" :subtitle="editing.name" @close="editing=null">
    <form @submit.prevent="save">
      <label>Price (USD)<input v-model="form.price" inputmode="decimal" required :disabled="editing.symbol==='USDT'" pattern="[0-9]+(\.[0-9]{1,12})?"></label>
      <label>Exchange inventory<input v-model="form.amount" inputmode="decimal" required pattern="[0-9]+(\.[0-9]{1,12})?"></label>
      <p v-if="editing.symbol==='USDT'" class="muted">USDT is fixed at 1 USD.</p>
      <p v-if="formError" class="formerror" role="alert">{{formError}}</p>
      <button :disabled="busy" class="center">{{busy?'Saving…':'Save changes'}}</button>
    </form>
  </Modal>
</div>
</template>
