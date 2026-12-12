import {createApp} from 'vue';
import App from './App.vue';
import router from './router.js';
import '@fontsource-variable/inter';
import '@fontsource-variable/sora';
import './style.css';
import './atlas.css';
createApp(App).use(router).mount('#app');
