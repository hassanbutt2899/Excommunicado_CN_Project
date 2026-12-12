<script setup>
import {ref,reactive,computed} from 'vue';
import {UserPlus,Search,UserCheck,UserX} from '@lucide/vue';
import PageHead from '../../components/PageHead.vue';
import ErrorBar from '../../components/ErrorBar.vue';
import Skeleton from '../../components/Skeleton.vue';
import Modal from '../../components/Modal.vue';
import {useData} from '../../load.js';
import {auth,call,toast,roleLabel} from '../../store.js';
import {when} from '../../format.js';
const {people,loading,error,reload}=useData({people:'/admin/users/'});
const admin=computed(()=>auth.user?.role==='admin');
const search=ref(''),creating=ref(false),pending=ref(null),busy=ref(false),formError=ref('');
const blank={name:'',email:'',phone:'',password:'',role:'user'};
const form=reactive({...blank});
const filtered=computed(()=>people.value.filter(p=>`${p.user_id} ${p.name} ${p.email} ${roleLabel(p.role)} ${p.status}`.toLowerCase().includes(search.value.toLowerCase())));
function open(){Object.assign(form,blank);formError.value='';creating.value=true}
async function create(){
  busy.value=true;formError.value='';
  try{await call('/admin/users/','POST',{...form});toast(`${roleLabel(form.role)} account created.`);creating.value=false;await reload()}
  catch(e){formError.value=e.message}finally{busy.value=false}
}
async function setStatus(person,status){
  busy.value=true;
  try{await call(`/admin/users/${person.user_id}/status`,'PATCH',{status});toast(`${person.name} is now ${status}.`);pending.value=null;await reload()}
  catch(e){toast(e.message,'error')}finally{busy.value=false}
}
</script>
<template>
<div>
  <PageHead :kicker="admin?'ADMINISTRATION / PEOPLE':'SERVICE / CUSTOMERS'" :title="admin?'People':'Customers'" :text="admin?'Manage customer and employee accounts.':'Create and manage customer accounts.'">
    <button class="center" @click="open"><UserPlus :size="16"/> {{admin?'New account':'New customer'}}</button>
  </PageHead>
  <ErrorBar :message="error" @retry="reload"/>
  <div class="panel">
    <div class="filters"><span class="searchbox"><Search :size="16"/><input v-model="search" placeholder="Search by name, email or status…" aria-label="Search accounts"></span></div>
    <Skeleton v-if="loading&&!people.length" :rows="6"/>
    <div v-else class="scroll"><table><thead><tr><th>ID</th><th>Name</th><th>Email</th><th v-if="admin">Role</th><th>Status</th><th>Created</th><th></th></tr></thead><tbody>
      <tr v-for="p in filtered" :key="p.user_id"><td>#{{p.user_id}}</td><td>{{p.name}}</td><td>{{p.email}}</td><td v-if="admin">{{roleLabel(p.role)}}</td><td><span :class="['tag',{off:p.status!=='active'}]">{{p.status}}</span></td><td>{{when(p.created_at)}}</td>
        <td class="right"><button v-if="p.status==='active'" class="ghost small" @click="pending=p"><UserX :size="14"/> Deactivate</button><button v-else class="ghost small" :disabled="busy" @click="setStatus(p,'active')"><UserCheck :size="14"/> Activate</button></td></tr>
    </tbody></table></div>
    <p v-if="!loading&&!filtered.length" class="empty">No matching accounts.</p>
  </div>
  <Modal v-if="creating" :title="admin?'New account':'New customer'" subtitle="Choose a temporary password and ask the person to change it." @close="creating=false">
    <form @submit.prevent="create">
      <label v-if="admin">Account role<select v-model="form.role"><option value="user">Customer</option><option value="employee">Employee</option></select></label>
      <label>Full name<input v-model="form.name" required maxlength="100"></label>
      <label>Email address<input v-model="form.email" type="email" required autocomplete="off"></label>
      <label>Phone number<input v-model="form.phone" type="tel" required></label>
      <label>Temporary password<input v-model="form.password" type="password" minlength="8" required autocomplete="new-password"></label>
      <p v-if="formError" class="formerror" role="alert">{{formError}}</p>
      <button class="center" :disabled="busy"><UserPlus :size="16"/> {{busy?'Creating…':'Create account'}}</button>
    </form>
  </Modal>
  <Modal v-if="pending" title="Deactivate account?" :subtitle="`${pending.name} will be signed out and unable to log in. You can reactivate the account later.`" @close="pending=null">
    <div class="actions"><button class="ghost" @click="pending=null">Cancel</button><button class="danger" :disabled="busy" @click="setStatus(pending,'inactive')">Deactivate</button></div>
  </Modal>
</div>
</template>
