<script setup>
import {computed} from 'vue';
import {Users,UserCheck,UserX,ReceiptText,ArrowUpRight} from '@lucide/vue';
import ErrorBar from '../../components/ErrorBar.vue';
import Stat from '../../components/Stat.vue';
import Skeleton from '../../components/Skeleton.vue';
import {useData} from '../../load.js';
import {auth} from '../../store.js';
import {when,initial} from '../../format.js';
const {people,records,loading,error,reload}=useData({people:'/admin/users/',records:'/transactions/'});
const active=computed(()=>people.value.filter(p=>p.status==='active').length);
const newest=computed(()=>[...people.value].reverse().slice(0,6));
</script>
<template>
<div>
  <section class="banner employee"><div class="kicker">EMPLOYEE PORTAL</div><h1>Service desk</h1><p>Welcome, {{auth.user?.name}}. Onboard customers and follow their activity.</p><RouterLink class="primary" to="/employee/customers">Manage customers <ArrowUpRight :size="16"/></RouterLink></section>
  <ErrorBar :message="error" @retry="reload"/>
  <div class="metrics even four">
    <Stat :icon="Users" label="CUSTOMERS" :value="people.length" hint="Registered accounts" :loading="loading"/>
    <Stat :icon="UserCheck" label="ACTIVE" :value="active" hint="Can sign in" :loading="loading"/>
    <Stat :icon="UserX" label="INACTIVE" :value="people.length-active" hint="Deactivated" :loading="loading"/>
    <Stat :icon="ReceiptText" label="TRANSACTIONS" :value="records.length" hint="Latest 200 shown" :loading="loading"/>
  </div>
  <section class="panel"><div class="sectionhead"><div><h2>Newest customers</h2><p class="muted">Most recently created accounts</p></div></div>
    <Skeleton v-if="loading"/>
    <template v-else><div v-for="p in newest" :key="p.user_id" class="asset"><span class="avatar">{{initial(p.name)}}</span><div><b>{{p.name}}</b><small>{{p.email}} · {{when(p.created_at)}}</small></div><span :class="['tag',{off:p.status!=='active'}]">{{p.status}}</span></div></template>
  </section>
  <p class="hint">Employees cannot trade, change prices, adjust inventory, freeze assets or manage staff accounts.</p>
</div>
</template>
