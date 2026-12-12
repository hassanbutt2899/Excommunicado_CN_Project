<script setup>
import {ref,computed} from 'vue';
import {Snowflake,Flame,Search} from '@lucide/vue';
import PageHead from '../../components/PageHead.vue';
import ErrorBar from '../../components/ErrorBar.vue';
import Skeleton from '../../components/Skeleton.vue';
import Modal from '../../components/Modal.vue';
import {useData} from '../../load.js';
import {call,toast} from '../../store.js';
import {qty} from '../../format.js';
const {rows,coins,people,loading,error,reload}=useData({rows:'/inventory/customer-balances',coins:'/crypto/',people:'/admin/users/'});
const search=ref(''),zero=ref(false),target=ref(null),reason=ref(''),busy=ref(false),formError=ref('');
const symbol=id=>coins.value.find(c=>c.crypto_id===id)?.symbol||'#'+id;
const person=id=>people.value.find(p=>p.user_id===id);
const matches=computed(()=>rows.value.filter(r=>(zero.value||r.is_frozen||Number(r.amount)>0)&&`${person(r.user_id)?.name} ${person(r.user_id)?.email} ${symbol(r.crypto_id)}`.toLowerCase().includes(search.value.toLowerCase())));
async function freeze(){
  busy.value=true;formError.value='';
  try{await call(`/freezes/${target.value.balance_id}`,'POST',{reason:reason.value});toast('Balance frozen.');target.value=null;await reload()}
  catch(e){formError.value=e.message}finally{busy.value=false}
}
async function release(r){
  busy.value=true;
  try{await call(`/freezes/${r.balance_id}/release`,'PATCH');toast('Balance released.');await reload()}
  catch(e){toast(e.message,'error')}finally{busy.value=false}
}
</script>
<template>
<div>
  <PageHead kicker="ADMINISTRATION / RISK" title="Balances and freezes" text="A frozen balance cannot be traded, deposited to or withdrawn from."/>
  <ErrorBar :message="error" @retry="reload"/>
  <div class="panel">
    <div class="filters"><span class="searchbox"><Search :size="16"/><input v-model="search" placeholder="Search customer or asset…" aria-label="Search balances"></span><label class="check"><input v-model="zero" type="checkbox"> Include zero balances</label></div>
    <Skeleton v-if="loading&&!rows.length" :rows="6"/>
    <div v-else class="scroll"><table><thead><tr><th>Customer</th><th>Asset</th><th>Balance</th><th>State</th><th></th></tr></thead><tbody><tr v-for="r in matches.slice(0,300)" :key="r.balance_id"><td>{{person(r.user_id)?.name||'#'+r.user_id}}<small>{{person(r.user_id)?.email}}</small></td><td>{{symbol(r.crypto_id)}}</td><td>{{qty(r.amount)}}</td><td><span :class="['tag',{off:r.is_frozen}]">{{r.is_frozen?'Frozen':'Available'}}</span></td><td class="right"><button v-if="r.is_frozen" class="ghost small" :disabled="busy" @click="release(r)"><Flame :size="14"/> Release</button><button v-else class="ghost small" @click="target=r;reason='';formError=''"><Snowflake :size="14"/> Freeze</button></td></tr></tbody></table></div>
    <p v-if="!loading&&!matches.length" class="empty">No matching balances.</p>
    <p v-if="matches.length>300" class="muted">Showing 300 of {{matches.length}}. Search to narrow the list.</p>
  </div>
  <Modal v-if="target" title="Freeze balance" :subtitle="`${person(target.user_id)?.name||'Customer'} · ${symbol(target.crypto_id)}`" @close="target=null">
    <form @submit.prevent="freeze"><label>Reason (recorded in the audit log)<input v-model="reason" required maxlength="500"></label><p v-if="formError" class="formerror" role="alert">{{formError}}</p><button class="danger center" :disabled="busy"><Snowflake :size="16"/> Freeze balance</button></form>
  </Modal>
</div>
</template>
