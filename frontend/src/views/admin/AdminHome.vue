<script setup>
import {computed} from 'vue';
import {Users,Briefcase,Coins,Snowflake,ReceiptText,ScrollText,ArrowUpRight,ShieldCheck} from '@lucide/vue';
import ErrorBar from '../../components/ErrorBar.vue';
import Stat from '../../components/Stat.vue';
import Skeleton from '../../components/Skeleton.vue';
import {useData} from '../../load.js';
import {auth} from '../../store.js';
import {when} from '../../format.js';
const {people,coins,records,freezes,logs,loading,error,reload}=useData({people:'/admin/users/',coins:'/crypto/',records:'/transactions/',freezes:'/freezes/',logs:'/inventory/audit-logs'});
const count=role=>people.value.filter(p=>p.role===role).length;
const frozen=computed(()=>freezes.value.filter(f=>!f.released_at).length);
const shortcuts=[['/admin/users','People','Customers and employees',Users],['/admin/market','Market','Prices and inventory',Coins],['/admin/balances','Balances','Freeze and release',Snowflake],['/admin/audit','Audit log','Every privileged action',ScrollText]];
</script>
<template>
<div>
  <section class="banner admin"><ShieldCheck class="bannericon" :size="120"/><div class="kicker">ADMINISTRATOR PORTAL</div><h1>Control center</h1><p>Signed in as {{auth.user?.name}}. Platform-wide oversight of the simulator.</p></section>
  <ErrorBar :message="error" @retry="reload"/>
  <div class="shortcuts"><RouterLink v-for="[to,label,text,icon] in shortcuts" :key="to" :to="to" class="panel shortcut"><component :is="icon" :size="22"/><b>{{label}}</b><small>{{text}}</small><ArrowUpRight class="go" :size="16"/></RouterLink></div>
  <div class="metrics even">
    <Stat :icon="Users" label="CUSTOMERS" :value="count('user')" hint="Accounts" :loading="loading"/>
    <Stat :icon="Briefcase" label="EMPLOYEES" :value="count('employee')" hint="Accounts" :loading="loading"/>
    <Stat :icon="Coins" label="ACTIVE ASSETS" :value="coins.length" hint="Listed coins" :loading="loading"/>
    <Stat :icon="Snowflake" label="FROZEN" :value="frozen" hint="Active freezes" :loading="loading"/>
    <Stat :icon="ReceiptText" label="TRANSACTIONS" :value="records.length" hint="Latest 200" :loading="loading"/>
    <Stat :icon="ScrollText" label="AUDIT EVENTS" :value="logs.length" hint="Latest 200" :loading="loading"/>
  </div>
  <section class="panel"><div class="sectionhead"><div><h2>Recent administrative activity</h2><p class="muted">From the audit log</p></div><RouterLink class="tag" to="/admin/audit">VIEW ALL</RouterLink></div>
    <Skeleton v-if="loading"/>
    <template v-else><div v-for="l in logs.slice(0,6)" :key="l.log_id" class="asset"><span class="coin"><ScrollText :size="15"/></span><div><b>{{l.action}}</b><small>{{l.details}}</small></div><strong class="muted">{{when(l.created_at)}}</strong></div></template>
  </section>
</div>
</template>
