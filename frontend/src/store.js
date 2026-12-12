import {reactive} from 'vue';
import {api} from './api.js';

export const auth=reactive({user:null,ready:false,offline:''});
export const toasts=reactive([]);
export const homeFor=role=>({user:'/dashboard',employee:'/employee',admin:'/admin'}[role]||'/login');
export const roleLabel=role=>({user:'Customer',employee:'Employee',admin:'Administrator'}[role]||role);

let toastId=0;
export function toast(message,type='success'){
  const id=++toastId; toasts.push({id,message,type});
  setTimeout(()=>dismiss(id),type==='error'?7000:4000);
}
export function dismiss(id){const i=toasts.findIndex(t=>t.id===id);if(i>=0)toasts.splice(i,1)}

export async function restore(){
  try{auth.user=await api('/auth/me');auth.offline=''}
  catch(e){auth.user=null;auth.offline=e.status===401?'':e.message}
  auth.ready=true;
}

let onExpired=()=>{};
export function setExpiredHandler(fn){onExpired=fn}
/** API call for signed-in pages: a 401 ends the local session. */
export async function call(path,method,body){
  try{return await api(path,method,body)}
  catch(e){
    if(e.status===401&&auth.user){auth.user=null;toast('Your session expired. Please sign in again.','error');onExpired()}
    throw e;
  }
}
/** Sign in, then confirm the real role with /auth/me matches the chosen portal. */
export async function signIn(email,password,portal){
  await api('/auth/login','POST',{email,password});
  let me;
  try{me=await api('/auth/me')}
  catch(e){throw new Error(e.status===401?'Login succeeded but the session cookie was not accepted. Use COOKIE_SECURE=false over HTTP and open the same localhost URL.':e.message)}
  const expected={customer:'user',employee:'employee',admin:'admin'}[portal];
  if(me.role!==expected){await api('/auth/logout','POST').catch(()=>{});throw new Error('This account does not belong to the selected portal.')}
  auth.user=me;
  return me;
}
export async function signOut(){
  try{await api('/auth/logout','POST')}
  catch(e){if(e.status!==401){toast('Sign out failed: '+e.message,'error');return false}}
  auth.user=null;return true;
}
