<script setup>
import {computed,ref,watch,onMounted,onBeforeUnmount} from 'vue';
import {useRoute,useRouter} from 'vue-router';
import {LayoutDashboard,ArrowLeftRight,Wallet,ReceiptText,Settings,LogOut,Users,Coins,Snowflake,ScrollText,ChevronDown} from '@lucide/vue';
import ToastHost from './components/ToastHost.vue';
import {auth,signOut,setExpiredHandler,roleLabel,homeFor,toast} from './store.js';
import {initial} from './format.js';
const route=useRoute(),router=useRouter();
const menu=ref(false),menuBox=ref(null),busy=ref(false);
const nav={
  user:[['/dashboard','Overview',LayoutDashboard],['/trade','Trade',ArrowLeftRight],['/wallet','Wallet',Wallet],['/records','Activity',ReceiptText]],
  employee:[['/employee','Service desk',LayoutDashboard],['/employee/customers','Customers',Users],['/records','Transactions',ReceiptText]],
  admin:[['/admin','Control center',LayoutDashboard],['/admin/users','People',Users],['/admin/market','Market',Coins],['/admin/balances','Balances',Snowflake],['/records','Transactions',ReceiptText],['/admin/audit','Audit log',ScrollText]],
};
const links=computed(()=>nav[auth.user?.role]||[]);
const signed=computed(()=>auth.user&&!route.meta.guest);
setExpiredHandler(()=>router.push('/login'));
watch(()=>route.path,()=>menu.value=false);
const outside=e=>{if(menu.value&&!menuBox.value?.contains(e.target))menu.value=false};
const escape=e=>{if(e.key==='Escape')menu.value=false};
onMounted(()=>{document.addEventListener('click',outside);document.addEventListener('keydown',escape)});
onBeforeUnmount(()=>{document.removeEventListener('click',outside);document.removeEventListener('keydown',escape)});
async function logout(){
  if(busy.value)return;busy.value=true;
  if(await signOut()){await router.push('/login');toast('Signed out.')}
  busy.value=false;
}
</script>
<template>
<div v-if="signed" class="shell signed" :data-role="auth.user.role">
  <aside class="sidebar">
    <RouterLink class="brand" :to="homeFor(auth.user.role)"><span class="mark">X</span><span>excommunicado<small>{{roleLabel(auth.user.role).toUpperCase()}} PORTAL</small></span></RouterLink>
    <div class="navlabel">WORKSPACE</div>
    <nav><RouterLink v-for="[to,label,icon] in links" :key="to" :to="to" exact-active-class="current"><component :is="icon" :size="18"/> {{label}}</RouterLink></nav>
    <div class="navlabel">PREFERENCES</div>
    <nav><RouterLink to="/settings" exact-active-class="current"><Settings :size="18"/> Settings</RouterLink></nav>
    <div class="sidebottom"><div class="lab"><i></i> Simulation environment<small>No real funds or assets</small></div><button class="ghost center" :disabled="busy" @click="logout"><LogOut :size="16"/> Sign out</button></div>
  </aside>
  <div class="workspace">
    <header class="top"><span>{{roleLabel(auth.user.role)}} <b>/</b> {{route.meta.title}}</span>
      <div ref="menuBox" class="profilemenu">
        <button class="profile" aria-haspopup="menu" :aria-expanded="menu" @click="menu=!menu"><span class="avatar">{{initial(auth.user.name)}}</span><span class="who">{{auth.user.name}}<small>{{roleLabel(auth.user.role)}}</small></span><ChevronDown :size="15"/></button>
        <Transition name="drop"><div v-if="menu" class="dropdown" role="menu">
          <div class="dropwho"><b>{{auth.user.name}}</b><small>{{auth.user.email}}</small></div>
          <RouterLink to="/settings" role="menuitem"><Settings :size="16"/> Settings</RouterLink>
          <button role="menuitem" class="logoutitem" :disabled="busy" @click="logout"><LogOut :size="16"/> Logout</button>
        </div></Transition>
      </div>
    </header>
    <main class="content"><RouterView v-slot="{Component}"><Transition name="page" mode="out-in"><component :is="Component" :key="route.path"/></Transition></RouterView></main>
    <footer>EXCOMMUNICADO © LAB EDITION <span>BSAI25009 / BSAI25021</span></footer>
  </div>
</div>
<RouterView v-else-if="route.meta.guest"/>
<ToastHost/>
</template>
