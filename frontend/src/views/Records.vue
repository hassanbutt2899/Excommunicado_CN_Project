<script setup>
import {ref,computed} from 'vue';
import {RefreshCw,Search} from '@lucide/vue';
import PageHead from '../components/PageHead.vue';
import ErrorBar from '../components/ErrorBar.vue';
import Skeleton from '../components/Skeleton.vue';
import {useData} from '../load.js';
import {auth} from '../store.js';
import {qty,when} from '../format.js';
const {coins,records,loading,error,reload}=useData({coins:'/crypto/',records:'/transactions/'});
const search=ref(''),filter=ref('all');
const symbol=id=>coins.value.find(c=>c.crypto_id===id)?.symbol||'#'+id;
const staff=computed(()=>auth.user?.role!=='user');
const filtered=computed(()=>records.value.filter(r=>(filter.value==='all'||r.type===filter.value)&&[r.transaction_id,r.user_id,r.type,symbol(r.from_crypto_id),symbol(r.to_crypto_id)].join(' ').toLowerCase().includes(search.value.toLowerCase())));
</script>
<template>
<div>
  <PageHead :kicker="staff?'OPERATIONS / LEDGER':'ACCOUNT / ACTIVITY'" title="Transaction history" :text="staff?'All customer transactions (latest 200).':'Your stored exchange records.'">
    <button class="ghost" :disabled="loading" @click="reload"><RefreshCw :size="15" :class="{spin:loading}"/> Refresh</button>
  </PageHead>
  <ErrorBar :message="error" @retry="reload"/>
  <div class="panel">
    <div class="filters"><span class="searchbox"><Search :size="16"/><input v-model="search" placeholder="Search transactions…" aria-label="Search transactions"></span><select v-model="filter" aria-label="Transaction type"><option value="all">All operations</option><option v-for="k in [...new Set(records.map(r=>r.type))]" :key="k">{{k}}</option></select></div>
    <Skeleton v-if="loading&&!records.length" :rows="6"/>
    <div v-else class="scroll"><table><thead><tr><th>ID</th><th v-if="staff">User</th><th>Operation</th><th>From</th><th>To</th><th>Sent</th><th>Received</th><th>Created</th></tr></thead><tbody><tr v-for="r in filtered" :key="r.transaction_id"><td>#{{r.transaction_id}}</td><td v-if="staff">{{r.user_id}}</td><td><span class="tag">{{r.type}}</span></td><td>{{symbol(r.from_crypto_id)}}</td><td>{{symbol(r.to_crypto_id)}}</td><td>{{qty(r.amount_sent)}}</td><td>{{qty(r.amount_received)}}</td><td>{{when(r.created_at)}}</td></tr></tbody></table></div>
    <p v-if="!loading&&!filtered.length" class="empty">No matching transactions.</p>
  </div>
</div>
</template>
