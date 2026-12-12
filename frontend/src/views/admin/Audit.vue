<script setup>
import {ref,computed} from 'vue';
import {Search,RefreshCw} from '@lucide/vue';
import PageHead from '../../components/PageHead.vue';
import ErrorBar from '../../components/ErrorBar.vue';
import Skeleton from '../../components/Skeleton.vue';
import {useData} from '../../load.js';
import {when} from '../../format.js';
const {logs,loading,error,reload}=useData({logs:'/inventory/audit-logs'});
const search=ref('');
const filtered=computed(()=>logs.value.filter(l=>`${l.action} ${l.details} ${l.actor_id} ${l.target_user_id??''}`.toLowerCase().includes(search.value.toLowerCase())));
</script>
<template>
<div>
  <PageHead kicker="ADMINISTRATION / AUDIT" title="Audit log" text="The latest 200 privileged actions."><button class="ghost" :disabled="loading" @click="reload"><RefreshCw :size="15" :class="{spin:loading}"/> Refresh</button></PageHead>
  <ErrorBar :message="error" @retry="reload"/>
  <div class="panel">
    <div class="filters"><span class="searchbox"><Search :size="16"/><input v-model="search" placeholder="Search actions…" aria-label="Search audit log"></span></div>
    <Skeleton v-if="loading&&!logs.length" :rows="6"/>
    <div v-else class="scroll"><table><thead><tr><th>ID</th><th>Action</th><th>Details</th><th>Actor</th><th>Target</th><th>When</th></tr></thead><tbody><tr v-for="l in filtered" :key="l.log_id"><td>#{{l.log_id}}</td><td><span class="tag">{{l.action}}</span></td><td>{{l.details}}</td><td>#{{l.actor_id}}</td><td>{{l.target_user_id?'#'+l.target_user_id:'—'}}</td><td>{{when(l.created_at)}}</td></tr></tbody></table></div>
    <p v-if="!loading&&!filtered.length" class="empty">No matching events.</p>
  </div>
</div>
</template>
