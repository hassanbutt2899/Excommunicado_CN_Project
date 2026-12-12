<script setup>
import {onMounted,onBeforeUnmount,ref} from 'vue';
import {X} from '@lucide/vue';
defineProps({title:String,subtitle:String});
const emit=defineEmits(['close']);
const box=ref(null);
let previous;
function key(e){
  if(e.key==='Escape') return emit('close');
  if(e.key!=='Tab') return;
  const items=[...box.value.querySelectorAll('button,input,select,textarea,a[href]')].filter(x=>!x.disabled);
  if(!items.length) return;
  const first=items[0],last=items[items.length-1];
  if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus()}
  else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus()}
}
onMounted(()=>{previous=document.activeElement;document.addEventListener('keydown',key);(box.value.querySelector('input,select')||box.value.querySelector('button'))?.focus()});
onBeforeUnmount(()=>{document.removeEventListener('keydown',key);previous?.focus?.()});
</script>
<template>
<Teleport to="body">
  <div class="overlay" @mousedown.self="emit('close')">
    <div ref="box" class="modal" role="dialog" aria-modal="true" :aria-label="title">
      <div class="modalhead">
        <div><h2>{{title}}</h2><p v-if="subtitle" class="muted">{{subtitle}}</p></div>
        <button class="iconbtn" aria-label="Close" @click="emit('close')"><X :size="18"/></button>
      </div>
      <slot/>
    </div>
  </div>
</Teleport>
</template>
