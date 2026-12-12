import {ref,onMounted} from 'vue';
import {call} from './store.js';
/** Load several endpoints together: {key: '/path'} -> reactive data with loading and error state. */
export function useData(paths,initialValues={}){
  const data=Object.fromEntries(Object.keys(paths).map(k=>[k,ref(initialValues[k]??[])]));
  const loading=ref(true),error=ref('');
  async function reload(){
    loading.value=true;error.value='';
    const keys=Object.keys(paths);
    const results=await Promise.allSettled(keys.map(k=>call(paths[k])));
    results.forEach((r,i)=>{if(r.status==='fulfilled')data[keys[i]].value=r.value});
    error.value=[...new Set(results.filter(r=>r.status==='rejected').map(r=>r.reason.message))].join(' · ');
    loading.value=false;
  }
  onMounted(reload);
  return {...data,loading,error,reload};
}
